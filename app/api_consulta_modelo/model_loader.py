import os
import tempfile
import tensorflow as tf
import joblib
from google.cloud import storage

# Nome do bucket no Google Cloud Storage onde os artefatos estão armazenados
BUCKET_NAME = "xsnapshot_composer_dataops_hml"

# Caminho do modelo LSTM dentro do bucket
MODEL_PATH = "lstm/tc04/lstm_return_model.keras"

# Caminho do scaler (ex: StandardScaler / MinMaxScaler)
SCALER_PATH = "lstm/tc04/return_scaler.pkl"

# Inicializa o cliente do GCS
# A autenticação ocorre via GOOGLE_APPLICATION_CREDENTIALS
client = storage.Client()


def download_from_gcs(blob_path: str) -> str:
    """
    Faz download de um arquivo do Google Cloud Storage
    para um arquivo temporário local.

    Args:
        blob_path (str): Caminho do arquivo dentro do bucket.

    Returns:
        str: Caminho do arquivo temporário salvo localmente.
    """

    # Extrai a extensão do arquivo (.keras ou .pkl)
    suffix = os.path.splitext(blob_path)[1]

    # Cria um arquivo temporário persistente
    # delete=False é importante pois o TensorFlow/joblib
    # precisa acessar o arquivo após o fechamento
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
        bucket = client.bucket(BUCKET_NAME)
        blob = bucket.blob(blob_path)

        # Faz o download do arquivo do GCS para o caminho local
        blob.download_to_filename(tmp_file.name)

        return tmp_file.name


def load_model_and_scaler():
    """
    Carrega o modelo LSTM e o scaler a partir do GCS.

    Returns:
        model: Modelo Keras carregado
        scaler: Scaler carregado via joblib
    """

    # Download do modelo e do scaler para arquivos temporários
    model_file = download_from_gcs(MODEL_PATH)
    scaler_file = download_from_gcs(SCALER_PATH)

    # Carrega o modelo Keras (.keras ou .h5)
    model = tf.keras.models.load_model(model_file)

    # Carrega o scaler (StandardScaler, MinMaxScaler, etc.)
    scaler = joblib.load(scaler_file)

    return model, scaler
