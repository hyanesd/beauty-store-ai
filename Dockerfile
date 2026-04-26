# Dockerfile para BeautyStore AI
FROM python:3.11-slim

LABEL maintainer="Universidad EAFIT"
LABEL description="API de tienda de maquillaje con asistente IA (Google Gemini)"
LABEL version="1.0.0"

WORKDIR /app

# Variables recomendadas
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Dependencias del sistema
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements primero 
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copiar proyecto
COPY . .

# Crear carpeta de base de datos
RUN mkdir -p /app/data

EXPOSE 8000

# Comando de inicio
CMD ["uvicorn", "src.infrastructure.api.main:app", "--host", "0.0.0.0", "--port", "8000"]