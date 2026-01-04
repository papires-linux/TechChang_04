# Comando para subir a API em modo desenvolvimento:
# uvicorn main:app --reload

from fastapi import FastAPI
from pydantic import BaseModel
import numpy as np
import os
from model_loader import load_model_and_scaler

# Quantidade de passos temporais usados pelo LSTM
# (default = 10, pode ser sobrescrito via variável de ambiente)
LOOKBACK = int(os.getenv("LOOKBACK", 10))

# Número de features usadas no modelo
# Neste caso: retorno e volume
N_FEATURES = 2  # return, volume

# Inicialização da aplicação FastAPI
app = FastAPI(
    title="LSTM Return Prediction API",
    version="1.0.0"
)

# Carrega o modelo treinado e o scaler
# Essa função normalmente carrega arquivos .h5/.keras e .pkl
model, scaler = load_model_and_scaler()


# Esquema de entrada da API usando Pydantic
# Garante validação automática dos dados
class PredictRequest(BaseModel):
    returns: list[float]   # Série de retornos (tamanho = LOOKBACK)
    volumes: list[float]  # Série de volumes (tamanho = LOOKBACK)


# Endpoint de predição
@app.post("/predict")
def predict(data: PredictRequest):

    # Validação do tamanho das séries
    if len(data.returns) != LOOKBACK or len(data.volumes) != LOOKBACK:
        return {
            "error": f"É necessário enviar exatamente {LOOKBACK} valores"
        }

    # Monta a matriz de entrada no formato:
    # (LOOKBACK, N_FEATURES)
    # Ex: [[ret1, vol1], [ret2, vol2], ...]
    X = np.column_stack([data.returns, data.volumes])

    # Aplica o scaler (o mesmo usado no treino)
    X_scaled = scaler.transform(X)

    # Ajusta para o formato esperado pelo LSTM:
    # (batch_size, timesteps, features)
    X_scaled = X_scaled.reshape(1, LOOKBACK, N_FEATURES)

    # Realiza a predição
    y_pred = model.predict(X_scaled)

    # Retorna o valor previsto como float nativo
    return {
        "predicted_return": float(y_pred[0][0])
    }


# Execução direta (útil para testes locais)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000, log_level="info")
