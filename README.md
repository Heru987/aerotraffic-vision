# 🚦 AeroTraffic-Vision
**Sistem Cerdas Pemantauan Volume Lalu Lintas Multi-Kelas & Fluktuasi Jejak Karbon CO₂ Real-Time Berbasis YOLOv8 + ByteTrack dengan Arsitektur Worker Terpisah**

Proyek Tugas Besar Mata Kuliah *Artificial Intelligence & Data Analytics* — Program Studi Teknik Elektro, Universitas Singaperbangsa Karawang (UNSIKA).

---

## 👥 Tim Pengembang & Peran
| Peran | Nama Anggota | Modul / File Utama |
|---|---|---|
| Project Manager | **Heru Nurwaskitho Aji** | Ruang lingkup, *Design Thinking*, manajemen risiko, `JOURNAL_PAPER.md` / `LAPORAN_TUGAS_BESAR.md` |
| Dataset Engineer | **Fulvian Faros Perdana** | `dataset_pipeline.py`, `traffic_dataset.yaml`, *split by session* anti-*data leakage* |
| AI Engineer | **Nouvaly Zahran** | `ai_worker.py`, `bytetrack_custom.yaml`, 7-step inference & telemetri per detik |
| Data Scientist | **Andrew Setiawan** | `evaluator_metrics.py`, evaluasi 3 dimensi, formulasi CO₂ & ambang batas |
| Software Engineer | **Noval Bani Putra** | `app_dashboard.py`, arsitektur worker asinkron, UI 5-panel, konfigurasi hosting |

---

## 📁 Struktur Kode Program
```text
AeroTraffic-Vision/
├── app_dashboard.py               # Antarmuka web interaktif Streamlit (5 panel + real-time trend + upload live)
├── ai_worker.py                   # Pipeline AI terpisah (YOLOv8n + ByteTrack + Bottom-Center + CO2 per detik)
├── dataset_pipeline.py            # Ekstraksi frame per sesi video & audit kualitas label YOLO
├── evaluator_metrics.py           # Evaluasi metrik 3 dimensi (Deteksi, Counting, Aplikasi) & zona emisi
├── bytetrack_custom.yaml          # Konfigurasi pelacak ByteTrack (track_buffer=45, fuse_score=True)
├── traffic_dataset.yaml           # Definisi path dataset & 3 kelas (car, bus, truck)
├── runtime_dashboard_state.json   # State JSON hasil worker termasuk per_second_timeline (00:00–00:47)
├── operator_settings.json         # Konfigurasi interaktif operator dari sidebar dashboard
├── test_traffic.mp4               # Video uji jalan raya (1920x1080, 25 FPS, 1.192 frame / 47 detik)
├── annotated_browser.mp4          # Video beranotasi H264 (kompatibel browser lokal & cloud)
├── yolov8n.pt                     # Bobot model YOLOv8n
├── requirements.txt               # Daftar dependensi Python
├── packages.txt                   # Dependensi OS Linux untuk hosting Streamlit Cloud (ffmpeg, libgl1)
├── Dockerfile                     # Konfigurasi container untuk hosting 24 jam (Hugging Face/Railway/Render)
├── .streamlit/config.toml         # Tema Command Center dark & konfigurasi headless server
├── INSTALL_DEPENDENCIES.bat       # Installer 1-klik Windows
├── JALANKAN_DASHBOARD.bat         # Launcher 1-klik dashboard Windows (portabel lintas laptop)
├── run_dashboard.ps1              # Script PowerShell menjalankan dashboard
├── run_worker.ps1                 # Script PowerShell menjalankan AI worker
├── run_evaluator.ps1              # Script PowerShell menjalankan skrip evaluasi
├── LAPORAN_TUGAS_BESAR.md         # Dokumen Laporan Tugas Besar lengkap (format Markdown)
└── HOSTING_24_JAM_GUIDE.md        # Panduan lengkap deploy web online 24 jam (Streamlit Cloud / HF Spaces)
```

---

## 🚀 Cara Menjalankan Program Secara Lokal

### Prasyarat
- **Python 3.10 – 3.14**
- Koneksi internet saat instalasi dependensi pertama kali.

### 1. Instalasi Dependensi
Atau cukup **klik ganda** berkas `INSTALL_DEPENDENCIES.bat` di Windows, atau jalankan lewat terminal di dalam folder `AeroTraffic-Vision`:
```powershell
python -m pip install -r requirements.txt
```
*(Catatan Windows bila ada drive D: terkunci BitLocker, bersihkan PATH D: terlebih dahulu atau jalankan `JALANKAN_DASHBOARD.bat`.)*

### 2. Menjalankan Aplikasi Web Dashboard (Mode Lokal)
**Cara termudah:** klik ganda **`JALANKAN_DASHBOARD.bat`**  
**Atau melalui terminal:**
```powershell
python -m streamlit run app_dashboard.py --server.port 8501
```
Buka browser ke alamat **`http://localhost:8501`**.

**Fitur Kontrol di Dashboard:**
- **▶ Live:** Memutar telemetri jejak karbon dan jumlah kendaraan detik demi detik (`00:00` → `00:47`) selaras dengan video.
- **⏸ Pause / ⏩ Penuh / 🔄 Reset:** Menghentikan sementara, langsung menampilkan kurva penuh 47 detik, atau mereset metrik ke nol.
- **🎞️ Scrubber Detik Video:** Geser ke detik tertentu (misal `00:40` saat puncak kepadatan).
- **🌿 Parameter Emisi & Ambang Batas:** Atur langsung panjang segmen (m), waktu tempuh segmen (detik), **Batas Baik**, dan **Batas Bahaya**.
- **📤 Upload Video Sendiri:** Unggah berkas `.mp4` baru dan jalankan inferensi YOLOv8 + ByteTrack langsung dari browser.

### 3. Menjalankan AI Processing Worker (Opsional / Re-Inferensi Video Baru)
Untuk memproses ulang `test_traffic.mp4` dari awal (menghasilkan ulang `runtime_dashboard_state.json` dan `annotated_browser.mp4`):
```powershell
python ai_worker.py
```

### 4. Menjalankan Evaluasi Data Scientist
Untuk melihat ringkasan metrik akurasi, distribusi zona **Baik / Waspada / Bahaya**, dan emisi per kelas pada terminal:
```powershell
python evaluator_metrics.py
```

### 5. Pipeline Persiapan Dataset (Untuk Training Ulang)
Letakkan video mentah ke folder `raw_videos/`, lalu jalankan audit label atau ekstraksi frame:
```powershell
python dataset_pipeline.py
```

---

## 🌐 Akses Online 24 Jam (Cloud Hosting)
Aplikasi sudah dilengkapi berkas konfigurasi cloud (`.streamlit/config.toml`, `packages.txt`, `requirements.txt`, `Dockerfile`).  
Lihat panduan langkah demi langkah di **[HOSTING_24_JAM_GUIDE.md](HOSTING_24_JAM_GUIDE.md)** untuk meng-online-kan website secara gratis 24 jam melalui **Streamlit Community Cloud** atau **Hugging Face Spaces**.
