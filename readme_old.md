


### Coleta e Pré-processamento dos Dados
Aplicação: app/api_ingestão

Descrição: Essa api tem como funcão pegar os dados pela a api yfinance e popular o tabela do do bigquery local com as informações atualizadas. 

Link : []

### Desenvolvimento do Modelo LSTM / Salvamento e Exportação do Modelo
Aplicação: app/modeloLSTM
Descrição: Essa api tem como funcão pegar os dados pela a api yfinance e popular o tabela do do bigquery local com as informações atualizadas. 
Link: []


```sql
WITH
  tabela_pred AS (
    SELECT 
      Date(prediction_date) AS dia, 
      predicted_close AS preco_final,
      'P' as status
    FROM `xinteroper-data-platform-dev.ds_dataops_testes.stock_data_predi`
    UNION ALL
    SELECT 
      date AS dia, 
      Close AS preco_final,
      'B' as status
    FROM `xinteroper-data-platform-dev.ds_dataops_testes.stock_data`
  )
SELECT *
FROM tabela_pred
ORDER BY dia DESC
```