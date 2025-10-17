# Cloud Run için Dockerfile (FFmpeg Destekli)
FROM python:3.11-slim

# 1. FFmpeg kurulumu
RUN apt-get update && \
    apt-get install -y ffmpeg && \
    rm -rf /var/lib/apt/lists/*

# 2. Çalışma dizinini ayarla
WORKDIR /app

# 3. Python bağımlılıklarını kopyala ve kur
COPY requirements_cloud.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# 4. Uygulama kodunu kopyala
COPY web_app.py .
COPY templates/ templates/

# 5. Flask'ın dinleyeceği portu ayarla (Cloud Run gereksinimi)
ENV PORT 8080

# 6. Uygulamayı başlatma komutu
CMD ["python", "web_app.py"]