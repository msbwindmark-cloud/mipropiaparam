# Usar imagen oficial de Python
FROM python:3.11-slim

# Evitar que Python genere archivos .pyc y permitir logs en tiempo real
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Establecer directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema para psycopg2 y utilidades
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependencias de Python
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el proyecto
COPY . /app/

# Crear directorios para estáticos y media
RUN mkdir -p /app/staticfiles /app/media

# Recopilar archivos estáticos
RUN python manage.py collectstatic --noinput

# Exponer el puerto que usa Hugging Face Spaces (7860 por defecto)
EXPOSE 7860

# Comando para ejecutar la aplicación con Gunicorn
# Usamos 0.0.0.0:7860 para que Hugging Face pueda redirigir el tráfico
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:7860"]
