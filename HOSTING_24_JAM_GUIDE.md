# 🌐 Panduan Hosting Online 24 Jam — AeroTraffic-Vision

Website `AeroTraffic-Vision` dibangun menggunakan **Streamlit** (`app_dashboard.py`) dengan ukuran total berkas kode + video demo (`annotated_browser.mp4` 14,5 MB + `test_traffic.mp4` 14,8 MB + model `yolov8n.pt` 6,5 MB + state JSON 42 KB) sekitar **36 MB**. Seluruh berkas konfigurasi cloud sudah disiapkan agar dapat langsung di-hosting **gratis 24 jam** dan diakses dari perangkat mana pun tanpa menyalakan laptop lokal.

---

## Opsi 1 (Paling Mudah & Gratis 24 Jam): Streamlit Community Cloud

Platform resmi dari Streamlit (`share.streamlit.io`) men-deploy langsung dari repositori GitHub dan berjalan 24/7 secara gratis.

### Berkas yang Sudah Disiapkan di Folder Ini
1. `requirements.txt` — dependensi Python (`streamlit`, `ultralytics`, `opencv-python-headless`, `altair`, `pandas`, `pillow`, `imageio-ffmpeg`)
2. `packages.txt` — paket OS Linux (`ffmpeg`, `libgl1`, `libglib2.0-0`)
3. `.streamlit/config.toml` — tema dark & mode headless
4. `.gitignore` — mengecualikan berkas besar sementara (`annotated_stream.mp4` 63 MB, `__pycache__/`) agar ukuran unggahan tetap ringan.

### Langkah Deploy (Sekitar 3 Menit)
1. **Buat Repositori Baru di GitHub** (misal nama: `aerotraffic-vision`, visibilitas **Public**).
2. **Upload seluruh isi folder `AeroTraffic-Vision`** ke repositori tersebut (pastikan `.gitignore` ikut ter-upload, atau jangan ikutkan `annotated_stream.mp4` karena melebihi batas 25 MB upload web GitHub—cukup pakai `annotated_browser.mp4` yang berukuran 14,5 MB).
   - Jika memakai Git CLI:
     ```bash
     git init
     git add .
     git commit -m "Deploy AeroTraffic-Vision final"
     git branch -M main
     git remote add origin https://github.com/<USERNAME>/aerotraffic-vision.git
     git push -u origin main
     ```
3. **Buka [https://share.streamlit.io](https://share.streamlit.io)** dan login dengan akun GitHub Anda.
4. Klik **"Create app"** → pilih **"Yup, I have an app"**:
   - **Repository:** `<USERNAME>/aerotraffic-vision`
   - **Branch:** `main`
   - **Main file path:** `app_dashboard.py`
5. Klik **"Deploy!"**. Tunggu 2–4 menit hingga proses instalasi `requirements.txt` & `packages.txt` selesai.
6. Aplikasi akan memperoleh URL publik permanen 24 jam, misalnya:
   `https://aerotraffic-vision.streamlit.app`

---

## Opsi 2 (Alternatif Gratis 24 Jam Tanpa GitHub): Hugging Face Spaces (Docker)

Jika ingin meng-upload lewat drag-and-drop tanpa GitHub:
1. Buat akun di [https://huggingface.co](https://huggingface.co) → klik **New Space**.
2. Isi nama Space (misal `aerotraffic-vision`), pilih SDK: **Docker** (Blank / Streamlit), Hardware: **CPU Basic (Free)**.
3. Upload seluruh isi folder proyek (termasuk `Dockerfile`, `app_dashboard.py`, `runtime_dashboard_state.json`, `annotated_browser.mp4`, `yolov8n.pt`, `requirements.txt`).
4. Hugging Face Spaces akan otomatis mem-build `Dockerfile` dan aplikasi aktif 24 jam di URL:
   `https://huggingface.co/spaces/<USERNAME>/aerotraffic-vision`

---

## Opsi 3 (Demo Cepat Instan Saat Presentasi / Dari Laptop Aktif)

Jika butuh tautan HTTPS publik seketika saat laptop sedang menyala (misalnya untuk uji akses dari HP atau laptop teman/dosen):
1. Jalankan dashboard lokal terlebih dahulu (`JALANKAN_DASHBOARD.bat`).
2. Gunakan Cloudflare Quick Tunnel:
   ```powershell
   winget install Cloudflare.cloudflared
   cloudflared tunnel --url http://localhost:8501
   ```
3. Salin tautan `https://<random-name>.trycloudflare.com` yang muncul. *(Catatan: Opsi 3 aktif selama laptop dan terminal menyala; untuk akses permanen 24 jam penuh gunakan **Opsi 1** atau **Opsi 2**.)*
