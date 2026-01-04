# 📈 Stock Data API

API desenvolvida em **FastAPI** para coletar dados históricos de ações via **Yahoo Finance (yfinance)** e persistir os dados no **Google BigQuery**, evitando duplicações.

---

## 🚀 Tecnologias Utilizadas

- Python 3.10+
- FastAPI
- yfinance
- Pandas
- Google BigQuery
- Uvicorn

---

## 🎯 Objetivo

- Baixar dados históricos de ações
- Normalizar os dados
- Persistir no BigQuery
- Evitar registros duplicados usando `MERGE`

---

## ⚙️ Configuração

### Variáveis de Ambiente

```bash
export PROJECT_ID="xinteroper-data-platform-dev"
export DATASET_ID="ds_dataops_testes"
export TABLE_FINAL="stock_data"
````

 Autenticação GCP
Local:

```bash
export GOOGLE_APPLICATION_CREDENTIALS=/caminho/service-account.json
````
Permissões necessárias:
- roles/bigquery.dataEditor
- roles/bigquery.jobUser

## Executando a API
```bash
uvicorn main:app --reload
````

### 📡 Endpoint Disponível
 POST /stock
Parâmetros (Query)
Nome	|Tipo	|Descrição
---|---|---
stock	|string	|Símbolo da ação (AAPL, PETR4.SA, ^BVSP)
start	|string	|Data inicial (YYYY-MM-DD)
end	|string	|Data final (YYYY-MM-DD)

#### Exemplo de chamada
```bash
curl -X POST "http://localhost:8000/stock?stock=AAPL&start=2023-01-01&end=2023-12-31"
```
Resposta
```json
{
  "symbol": "AAPL",
  "tabela_final": "xinteroper-data-platform-dev.ds_dataops_testes.stock_data",
  "rows_loaded": 252
}
```

### Estratégia de Carga no BigQuery
1. Dados carregados em tabela _staging
2. Tabela staging é sobrescrita a cada execução
3. `MERGE` insere apenas registros inexistentes
4. Chave lógica:
- stock
- Date

### Compatibilidade de Deploy
- Cloud Run
- Vertex AI
- Kubernetes
- VM GCP

### ⚠️ Observações Importantes
- O yfinance pode retornar colunas MultiIndex
- Datas são convertidas para string antes do load
- O BigQuery faz o cast final para DATE
