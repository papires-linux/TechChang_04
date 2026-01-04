# 📈 LSTM Return Prediction API

API desenvolvida em **FastAPI** para realizar predição de retorno financeiro utilizando um modelo **LSTM** treinado previamente.

---

## 🚀 Tecnologias Utilizadas

- Python 3.10+
- FastAPI
- TensorFlow / Keras
- NumPy
- Scikit-learn
- Uvicorn

---

## 🧠 Modelo

- Tipo: LSTM
- Entrada:
  - Retornos (`returns`)
  - Volumes (`volumes`)
- Janela temporal (`LOOKBACK`): configurável via variável de ambiente
- Saída:
  - Retorno previsto para o próximo período


---

## ⚙️ Configuração

### Criar ambiente virtual

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### Instalar dependências
```bash
pip install -r requirements.txt
````

### Variáveis de ambiente (opcional)
````
export LOOKBACK=10
````

Se não definido, o valor padrão será 10.

### Executando a API
Modo desenvolvimento
````
uvicorn main:app --reload
````

Modo produção (exemplo)
````
uvicorn main:app --host 0.0.0.0 --port 8000
````

### Endpoint Disponível
🔹 POST /predict
Request body (JSON)
```json
{
  "returns": [0.01, -0.02, 0.005, 0.003, 0.01, -0.004, 0.002, 0.006, -0.001, 0.004],
  "volumes": [1200, 1300, 1250, 1400, 1350, 1500, 1450, 1600, 1550, 1700]
}
```

⚠️ O tamanho das listas deve ser exatamente igual ao valor de LOOKBACK.

Response (JSON)
```json
{
  "predicted_return": 0.00327
}
````

### Validações Implementadas

- Verificação do tamanho da janela temporal
- Tipagem forte via Pydantic
- Uso do mesmo scaler do treinamento

### Deploy

Essa API é compatível com:
- Google Cloud Run
- Vertex AI (custom container)
- Docker
- Kubernetes


# 
# 🧠 Model Loader – GCS

Módulo responsável por carregar um modelo **LSTM (Keras)** e um **scaler (Scikit-learn)** diretamente do **Google Cloud Storage (GCS)** para uso em APIs FastAPI, Cloud Run ou Vertex AI.

---

## 📌 Objetivo

- Centralizar o carregamento do modelo treinado
- Evitar versionamento local de artefatos
- Permitir deploy stateless (Cloud Run / Vertex AI)

---

## 🚀 Tecnologias

- Python 3.10+
- TensorFlow / Keras
- Scikit-learn
- Joblib
- Google Cloud Storage SDK

---

###  Autenticação
O acesso ao GCS utiliza **Application Default Credentials**.

### Opções:

#### Local
```bash
export GOOGLE_APPLICATION_CREDENTIALS=/caminho/para/service-account.json
````

Cloud Run / Vertex AI
- Utilize uma *Service Account*
- Garanta permissão:
- roles/storage.objectViewer

### Funções Disponíveis
🔹 download_from_gcs(blob_path: str) -> str
Faz o download de um arquivo do GCS para um arquivo temporário local.
- Preserva a extensão (.keras, .pkl)
- Compatível com TensorFlow e Joblib

🔹 load_model_and_scaler()
Carrega:
- Modelo LSTM (tf.keras.models.load_model)
- Scaler (joblib.load)

Retorno:
```python
model, scaler
```

### Exemplo de Uso
```python
from model_loader import load_model_and_scaler
model, scaler = load_model_and_scaler()
y_pred = model.predict(X_scaled)
```

### Compatibilidade de Deploy
- Cloud Run
- Vertex AI (Custom Container)
- Kubernetes0
- FastAPI


#### Observações
O uso de arquivos temporários evita problemas de escrita em ambientes serverless

delete=False é necessário para compatibilidade com TensorFlow


## Explicação do que acontece na api consulta modelo
1️⃣ O que é cada parâmetro que sua API recebe

Sua API recebe uma lista com dois vetores:

{
  "returns": [...],
  "volumes": [...]
}

🔹 returns

➡️ Retorno do ativo em cada passo de tempo.

Na prática, quase sempre é calculado como:

Retorno simples
return_t = (preco_t / preco_{t-1}) - 1


ou

Retorno logarítmico (mais comum em ML financeiro)
return_t = ln(preco_t / preco_{t-1})


📌 O que isso representa para o modelo?

Direção do movimento (subiu ou caiu)

Intensidade da variação

Remove o efeito do preço absoluto (R$10 vs R$1000)

👉 Por isso LSTM nunca aprende preço bruto, mas sim retorno.

🔹 volumes

➡️ Volume negociado do ativo no mesmo passo de tempo.

Normalmente:

Volume diário

Ou volume normalizado / padronizado

📌 O que isso representa para o modelo?

Força do movimento

Confirmação de tendência

Ajuda a diferenciar ruído de movimento relevante

Exemplo clássico:

Retorno alto + volume alto → movimento forte

Retorno alto + volume baixo → possível ruído

2️⃣ O que o modelo retorna: predicted_return

Sua API retorna:

{
  "predicted_return": 0.0123
}


➡️ Isso significa:

Previsão do retorno do próximo passo de tempo (D+1, D+7, etc)
(depende de como você treinou o modelo)

📌 Importante:

Não é preço

É retorno previsto

Para converter em preço depois:

preco_futuro = preco_atual * (1 + predicted_return)

ou (log-return):

preco_futuro = preco_atual * exp(predicted_return)

