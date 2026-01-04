# Comando para subir a API localmente em modo desenvolvimento:
# uvicorn main:app --reload

import yfinance as yf
import pandas as pd
import os

from google.cloud import bigquery
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
from datetime import datetime

# ===============================
# Variáveis de ambiente
# ===============================

# Projeto GCP
PROJECT_ID = os.getenv("PROJECT_ID", "xinteroper-data-platform-dev")

# Dataset BigQuery
DATASET_ID = os.getenv("DATASET_ID", "ds_dataops_testes")

# Tabela final onde os dados serão persistidos
TABLE_FINAL = os.getenv("TABLE_FINAL", "stock_data")

# Coluna usada como chave lógica (neste caso, o símbolo da ação)
CHAVE_UNICA = os.getenv("CHAVE_UNICA", "stock")

# ===============================
# Inicialização da API
# ===============================

app = FastAPI(
    title="Stock Data API",
    description="""
    Aplicação FastAPI que expõe um endpoint para:
    - Baixar dados históricos de ações via Yahoo Finance (yfinance)
    - Persistir os dados no BigQuery
    - Evitar duplicação usando MERGE
    """
)

# ===============================
# Função de carga no BigQuery
# ===============================

def carregar_parquet_bq_sem_duplicar(
    df,
    project_id,
    dataset_id,
    tabela_final,
    chave_unica
):
    """
    Carrega um DataFrame no BigQuery utilizando uma tabela staging
    e realiza MERGE para evitar duplicação de registros.
    """

    # Nome da tabela staging
    tabela_staging = f"{tabela_final}_staging"

    # Cliente BigQuery
    client = bigquery.Client(project=project_id)

    # Schema explícito da tabela
    schema = [
        bigquery.SchemaField("Date", "STRING"),
        bigquery.SchemaField("Open", "FLOAT"),
        bigquery.SchemaField("High", "FLOAT"),
        bigquery.SchemaField("Low", "FLOAT"),
        bigquery.SchemaField("Close", "FLOAT"),
        bigquery.SchemaField("Volume", "INTEGER"),
        bigquery.SchemaField("stock", "STRING")
    ]

    # Configuração do job de carga
    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE",  # staging sempre é sobrescrita
        schema=schema,
    )

    # Referência completa da tabela staging
    staging_ref = f"{project_id}.{dataset_id}.{tabela_staging}"

    # Carrega o DataFrame para a tabela staging
    load_job = client.load_table_from_dataframe(
        df,
        staging_ref,
        job_config=job_config
    )

    # Aguarda finalização do job
    load_job.result()

    print(f"Staging {tabela_staging} carregada com sucesso.")

    # SQL MERGE para evitar duplicação
    merge_sql = f"""
        MERGE `{project_id}.{dataset_id}.{tabela_final}` T
        USING `{project_id}.{dataset_id}.{tabela_staging}` S
        ON T.stock = S.stock 
           AND CAST(T.Date AS DATE) = CAST(S.Date AS DATE)
        WHEN NOT MATCHED THEN
          INSERT (Date, Close, High, Low, Open, Volume, stock)
          VALUES (
            CAST(S.Date AS DATE),
            S.Close,
            S.High,
            S.Low,
            S.Open,
            S.Volume,
            S.stock
          )
    """

    # Executa o MERGE
    query_job = client.query(merge_sql)
    query_job.result()

    print("MERGE concluído. Dados novos inseridos sem duplicação.")

# ===============================
# Endpoint da API
# ===============================

@app.post("/stock")
def post_stock_data(
    stock: str = Query(..., description="Símbolo da ação, ex: AAPL, PETR4.SA, ^BVSP"),
    start: str = Query(..., description="Data inicial no formato YYYY-MM-DD"),
    end: str = Query(..., description="Data final no formato YYYY-MM-DD"),
):
    """
    Endpoint que:
    - Baixa dados históricos do Yahoo Finance
    - Normaliza o DataFrame
    - Persiste os dados no BigQuery
    """

    # Validação do formato das datas
    try:
        datetime.strptime(start, "%Y-%m-%d")
        datetime.strptime(end, "%Y-%m-%d")
    except ValueError:
        return JSONResponse(
            status_code=400,
            content={"error": "Formato de data inválido. Use YYYY-MM-DD."}
        )

    # Download dos dados via yfinance
    try:
        df = yf.download(stock, start=start, end=end)

        if df.empty:
            return JSONResponse(
                status_code=404,
                content={"error": "Nenhum dado encontrado para esse símbolo ou período."}
            )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

    # Tratamento para colunas MultiIndex (problema comum do yfinance)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [col[0] for col in df.columns.values]

    # Reseta índice para transformar Date em coluna
    df = df.reset_index()

    # Converte Date para string
    if "Date" in df.columns:
        df["Date"] = df["Date"].astype(str)

    # Adiciona o símbolo da ação
    df["stock"] = stock

    print("Iniciando carga para BigQuery...")

    # Carga no BigQuery sem duplicação
    carregar_parquet_bq_sem_duplicar(
        df,
        PROJECT_ID,
        DATASET_ID,
        TABLE_FINAL,
        CHAVE_UNICA
    )

    table_final = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_FINAL}"

    # Resposta final
    response = JSONResponse(
        content={
            "symbol": stock,
            "tabela_final": table_final,
            "rows_loaded": len(df)
        }
    )

    print("JSONResponse:", response)
    return response


# Execução direta (teste local)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000, log_level="info")
