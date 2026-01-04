# 📈 Tech Challenge Fase 4 – Previsão de Ativos Financeiros com LSTM

Este repositório contém o projeto desenvolvido para o **Tech Challenge – Fase 4 (Pós-Tech FIAP / MLET)**, cujo objetivo é construir uma **arquitetura de dados e ML** capaz de:

- Coletar dados financeiros
- Armazená-los em ambiente analítico
- Treinar um modelo **LSTM (Long Short-Term Memory)**
- Disponibilizar previsões via **API**
- Preparar o projeto para execução em **containers (Docker)** e **Vertex AI**

---

## 🧠 Visão Geral da Arquitetura

![Arquitetura do Projeto](layout_tc04.jpg)

O projeto é dividido em **três grandes componentes**:

1. **API de Ingestão de Dados**  
2. **Treinamento e versionamento do Modelo LSTM**  
3. **API de Consulta ao Modelo (Inference)**

---

## 📂 Estrutura do Repositório

```
tc04/
├── app/
│   ├── api_ingestão/
│   │   ├── main.py
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── readme.md
│   │
│   ├── ModeloLSTM/
│   │   ├── modelo_lstm.py
│   │   └── modelo_lstm.ipynb
│   │
│   └── api_consulta_modelo/
│       ├── main.py
│       ├── model_loader.py
│       ├── Dockerfile
│       ├── requirements.txt
│       └── readme.md
│
├── layout_tc04.jpg
├── Pos_Tech - MLET - Tech Challenge Fase 4.pdf
├── .gitignore
└── README.md
```

---

## 1️⃣ API de Ingestão de Dados

**Caminho:** `app/api_ingestão`

### 🎯 Objetivo
Responsável por **coletar dados históricos de ativos financeiros** utilizando a biblioteca `yfinance` e armazená-los em uma tabela analítica (BigQuery/local).

### ⚙️ Funcionalidades
- Consulta de dados de mercado (Open, High, Low, Close, Volume)
- Padronização e limpeza dos dados
- Persistência em base analítica

### 🧪 Execução Local

```bash
cd app/api_ingestão
pip install -r requirements.txt
python main.py
```

### 🐳 Execução com Docker

```bash
docker build -t api-ingestao .
docker run -p 8080:8080 api-ingestao
```

---

## 2️⃣ Treinamento do Modelo LSTM

**Caminho:** `app/ModeloLSTM`

### 🎯 Objetivo
Criar, treinar, avaliar e salvar um **modelo LSTM** para previsão de retorno/preço futuro de ativos financeiros.

### 🧠 Modelo
- Arquitetura baseada em **Keras / TensorFlow**
- Entrada: janelas temporais de **returns** e **volumes**
- Saída: `predicted_return`

### 📊 Métricas Avaliadas
- MAE (Mean Absolute Error)
- RMSE (Root Mean Squared Error)
- Comparação com baseline (retorno = 0)

### 💾 Artefatos Gerados
- Modelo treinado: `.keras`
- Scaler / objetos auxiliares: `.pkl`

### ▶️ Execução

```bash
cd app/ModeloLSTM
python modelo_lstm.py
```

---

## 3️⃣ API de Consulta ao Modelo (Inference)

**Caminho:** `app/api_consulta_modelo`

### 🎯 Objetivo
Disponibilizar o modelo treinado via **API REST**, permitindo a realização de previsões sob demanda.

### 🔌 Endpoint Principal

**POST** `/predict`

#### 📥 Payload de Entrada
```json
{
  "returns": [0.01, -0.02, 0.015],
  "volumes": [1200000, 1350000, 1100000]
}
```

#### 📤 Resposta
```json
{
  "predicted_return": 0.0123
}
```

### 🧠 Funcionamento
- Carregamento do modelo `.keras`
- Carregamento do scaler `.pkl`
- Pré-processamento dos dados
- Execução da inferência

### ▶️ Execução Local

```bash
cd app/api_consulta_modelo
pip install -r requirements.txt
python main.py
```

### 🐳 Execução com Docker

```bash
docker build -t api-modelo .
docker run -p 8081:8081 api-modelo
```

---

## ☁️ Preparação para Vertex AI

O projeto foi estruturado para:

- Versionamento de modelos
- Exportação compatível com Vertex AI
- Execução via containers
- Separação clara entre **treinamento** e **serving**

---

## 🗄️ Consulta Analítica (Exemplo SQL)

```sql
WITH tabela_pred AS (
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
ORDER BY dia DESC;
```

---

## 🚀 Tecnologias Utilizadas

- Python 3.11
- TensorFlow / Keras
- Pandas / NumPy
- yFinance
- FastAPI
- Docker
- Google Cloud / Vertex AI

---

## 👨‍🎓 Contexto Acadêmico

Projeto desenvolvido como parte do **Tech Challenge – Fase 4** da **Pós-Tech FIAP (Machine Learning Engineering & AI)**. Projeto acadêmico – uso educacional.

## Video do youtube com a demostração do projeto
[🎥 youtube] (https://youtu.be/mxkkxpuKK20)

