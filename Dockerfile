FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-nep \
    tesseract-ocr-sin \
    poppler-utils \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Prepare local model cache directory
RUN mkdir -p /app/models
ENV TRANSFORMERS_CACHE=/app/models
ENV HF_HOME=/app/models
ENV HF_HUB_ENABLE_HF_TRANSFER=1

# (Optional) Model download removed to avoid network/401 issues during build

COPY . .

RUN python manage.py collectstatic --noinput || true
RUN python manage.py makemigrations translator || true
RUN python manage.py migrate || true

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120", "--worker-class", "sync", "config.wsgi:application"]
