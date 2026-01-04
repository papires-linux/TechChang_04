# Imagem base estável (compatível com TensorFlow)
FROM python:3.12-slim

# Evita arquivos .pyc e logs desnecessários
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV GOOGLE_APPLICATION_CREDENTIALS="/app/credentials/service_account.json"

# copiar credenciais
COPY credentials/credentials.json /app/credentials/service_account.json


# Diretório de trabalho
WORKDIR /app

# Dependências do sistema (necessárias para TF / sklearn)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copia requirements primeiro (melhor cache)
COPY requirements.txt .

# Instala dependências Python
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copia o código
COPY . .

# Porta padrão (Cloud Run usa 8080)
EXPOSE 8080

# Variáveis de ambiente
ENV PORT=8080
ENV LOOKBACK=30

# Comando de execução
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
