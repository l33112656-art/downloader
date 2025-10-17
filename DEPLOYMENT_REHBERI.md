# Cloud Run Üzerinden Kalıcı İnternet Sitesi Olarak Yayınlama

Bu rehber, Flask uygulamanızı Google Cloud Run kullanarak 7/24 çalışan ve genel bir URL'ye sahip bir internet sitesi haline getirme adımlarını açıklar.

## GEREKLİLER

- Bir Google Cloud Hesabı (Faturalandırma etkin olmalı)
- Bilgisayarınızda kurulu Google Cloud CLI (gcloud)
- Tüm dosyalarınızın (web_app.py, templates/index.html, requirements_cloud.txt, Dockerfile) tek bir ana klasörde (yt-downloader-app) olması

## 1. Dosya Yapısının Son Hali

```
yt-downloader-app/
├── web_app.py              # Bulut uyumlu arka plan kodu
├── requirements_cloud.txt   # Python paketleri
├── Dockerfile              # FFmpeg ve ortamı kuran talimatlar
└── templates/
    └── index.html          # Web arayüzü
```

## 2. Google Cloud'da Kimlik Doğrulama

Komut İstemi'nizi açın ve Google Cloud'a giriş yapın:

```bash
gcloud auth login
gcloud config set project [PROJE_IDNIZ]  # Projenizin ID'sini buraya yazın
```

## 3. Uygulamayı Cloud Run'a Dağıtma

Ana klasörünüzün (yt-downloader-app) içinde olduğunuzdan emin olun ve aşağıdaki komutu çalıştırın. Bu komut:

- Dockerfile kullanarak bir Docker görüntüsü oluşturur (bu, ffmpeg'i kurar)
- Görüntüyü Google Container Registry'ye yükler
- Cloud Run'da yeni bir servis başlatır ve hizmeti genel erişime açar (--allow-unauthenticated)

```bash
gcloud run deploy yt-downloader-service \
    --source . \
    --region=us-central1 \
    --platform=managed \
    --allow-unauthenticated \
    --memory=1Gi \
    --timeout=600  # 10 dakika zaman aşımı (uzun videolar için)
```

## 4. Sonuç ve İnternet Sitesi URL'si

Dağıtım tamamlandığında, CMD size uygulamanızın genel URL'sini (Internet Sitesi Adresi) gösterecektir.

**Örnek Çıktı:**
```
Service [yt-downloader-service] revision [yt-downloader-service-00001] has been deployed and is serving 100 percent of traffic.
Service URL: https://yt-downloader-service-xxxxxx-uc.a.run.app
```

Bu Service URL artık sizin **7/24 çalışan** ve tüm kullanıcıların erişebileceği internet sitenizdir. Bu adresi tarayıcınızda açarak indirme aracınızı kullanmaya başlayabilirsiniz. 

**Artık yerel yönetici yetkisi kısıtlamaları veya 127.0.0.1 sınırlaması yoktur!**

## 5. Alternatif: Render.com (Daha Kolay)

Eğer Google Cloud karmaşık geliyorsa, Render.com daha basit:

1. GitHub'a kodunuzu yükleyin
2. Render.com → New Web Service
3. GitHub repo'yu seçin
4. Build Command: `pip install -r requirements_cloud.txt`
5. Start Command: `python web_app.py`
6. Deploy → URL'nizi alın

## 6. Önemli Notlar

- **FFmpeg:** Dockerfile ile otomatik kurulur
- **Süre Kontrolü:** 2 saat sınırı korunur
- **Kalite:** MP4/H.264 + AAC birleştirme aktif
- **Maliyet:** Cloud Run sadece kullanıldığında ücret alır
- **Ölçekleme:** Otomatik olarak trafiğe göre ayarlanır
