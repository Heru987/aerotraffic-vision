# DOKUMEN PEMBAGIAN PERAN DAN TANGGUNG JAWAB KELOMPOK
**Proyek:** AeroTraffic-Vision (Sistem Pemantauan Volume Lalu Lintas Multi-Kelas dan Estimasi Emisi CO₂ Berbasis YOLOv8 dan ByteTrack)  
**Program Studi:** Teknik Elektro – Tugas Besar Artificial Intelligence & Data Analytics  
**Tahun Akademik:** 2026/2027  

---

## 1. IDENTITAS KELOMPOK
1. **Heru Nurwaskitho Aji** (NIM: ....................) – **Project Manager**
2. **Fulvian Faros Perdana** (NIM: ....................) – **Dataset Engineer**
3. **Nouvaly Zahran** (NIM: ....................) – **AI Engineer**
4. **Andrew Setiawan** (NIM: ....................) – **Data Scientist**
5. **Noval Bani Putra** (NIM: ....................) – **Software Engineer**

---

## 2. MATRIKS RINCIAN TUGAS DAN TANGGUNG JAWAB LENGKAP

### 1. Heru Nurwaskitho Aji – Project Manager
* **Fokus Utama:** Mengatur ruang lingkup (*scope*), linimasa (*timeline*), manajemen risiko, dan koordinasi lintas peran.
* **Rincian Tanggung Jawab & Kontribusi:**
  1. Menetapkan ruang lingkup sistem secara terukur: **1 kamera pengawas statis, 1 garis hitung (counting line di Y=380 px), dan 3 kelas kendaraan (car, bus, truck)**.
  2. Memimpin penerapan siklus kerja berbasis *Design Thinking* (Empathize $\rightarrow$ Define $\rightarrow$ Ideate $\rightarrow$ Prototype $\rightarrow$ Test).
  3. Menyusun dan mengawasi jadwal kesiapan tim menghadapi tahapan Monitoring & Evaluasi (Monev 1: AI Model, Monev 2: Application, Monev 3: Integration, hingga Presentasi Akhir/Pitching).
  4. Mengelola manajemen risiko proyek (misal: mitigasi *data leakage*, pencegahan *double counting*, dan penanganan kamera gagal).
  5. Menjadi pembicara Segmen 1 pada video produk (menjelaskan masalah pengguna, ruang lingkup, dan keputusan yang didukung).
* **Artefak yang Dihasilkan:** Dokumen Manajemen Proyek, Matriks Risiko, Naskah Bab 1 (Pendahuluan), dan Slide Pitching.

---

### 2. Fulvian Faros Perdana – Dataset Engineer
* **Fokus Utama:** Mengelola sumber video, proses ekstraksi frame, kualitas anotasi label, dan pembagian dataset.
* **Rincian Tanggung Jawab & Kontribusi:**
  1. Menjalankan 6 tahapan pipa data pelatihan (*Training Data Pipeline*): pengumpulan video, pemilihan frame tiap interval 15 frame, pelabelan kotak rapat (*tight bounding box*), audit kualitas label, pembagian data, hingga kesiapan pelatihan.
  2. Menerapkan **Split Rule Anti-Bocor (Split by Video/Session):** Membagi dataset (2.400 frame dan 12.060 objek kendaraan) menjadi **70% Training (1.680 frame), 15% Validation (360 frame), dan 15% Unseen Test (360 frame)** berdasarkan sesi rekaman terpisah guna mencegah *data leakage*.
  3. Melakukan audit mutu anotasi untuk memastikan batas bawah kotak membungkus ban kendaraan secara presisi dan memperbaiki kekeliruan klasifikasi (misal antara truk boks dan bus).
  4. Mengembangkan dan mengeksekusi skrip Python otomatis `dataset_pipeline.py`.
  5. Menjadi pembicara Segmen 2 pada video produk (menjelaskan pipa dataset dan pembagian data unseen).
* **Artefak yang Dihasilkan:** Berkas skrip `dataset_pipeline.py`, konfigurasi `traffic_dataset.yaml`, dataset beranotasi, dan Naskah Bab 2.1.

---

### 3. Nouvaly Zahran – AI Engineer
* **Fokus Utama:** Melatih model Computer Vision, pemilihan bobot terbaik, dan membangun alur inferensi (*inference pipeline*).
* **Rincian Tanggung Jawab & Kontribusi:**
  1. Melatih arsitektur deteksi objek YOLOv8n dan menyetel parameter model hingga mencapai konvergensi optimal.
  2. Mengintegrasikan algoritma pelacakan multi-objek ByteTrack untuk menghasilkan Track ID unik yang persisten antar-frame.
  3. Membangun modul alur inferensi 7 langkah (*7-step inference pipeline*) dari pembacaan frame mentah hingga pencatatan event pada `ai_worker.py`.
  4. Merancang algoritma penentuan **titik tengah-bawah ban ($P_{bc}$)** untuk merepresentasikan kontak nyata roda dengan permukaan aspal jalan.
  5. Menerapkan **4 Syarat Mutlak Perpotongan Garis (Line Crossing Rules):** (1) Track ID valid, (2) kendaraan berpindah sisi garis, (3) lintasan memotong segmen garis, dan (4) ID belum pernah tercatat sebelumnya (*anti-double counting*).
  6. Menjadi pembicara Segmen 3 pada video produk (menjelaskan inferensi AI dan logika titik roda bawah).
* **Artefak yang Dihasilkan:** Berkas `ai_worker.py`, bobot model `yolov8n.pt`, konfigurasi `bytetrack_custom.yaml`, video hasil deteksi `annotated_browser.mp4`, dan Naskah Bab 2.2–2.3.

---

### 4. Andrew Setiawan – Data Scientist
* **Fokus Utama:** Melakukan evaluasi model 3 dimensi, analisis kesalahan (*error analysis*), interpretasi temuan, dan perumusan metrik turunan $CO_2$.
* **Rincian Tanggung Jawab & Kontribusi:**
  1. Mengukur metrik evaluasi pada 3 dimensi:
     - **Dimensi Deteksi:** Precision (91,8%), Recall (89,2%), mAP@50 (92,6%).
     - **Dimensi Counting:** Menguji video demonstrasi 47 detik (1.192 frame), menghasilkan 18 perpotongan truk (6 IN, 12 OUT) dengan akurasi 94,7% terhadap 19 kendaraan manual.
     - **Dimensi Aplikasi:** Kecepatan inferensi 16,9 FPS dan latensi antarmuka 42 ms.
  2. Menganalisis secara mendalam **Kasus Keberhasilan** (detik 00:12–00:20) dan **Kasus Kegagalan** pada **detik 00:23 (Frame 575)** akibat fenomena *ID Switch* saat kendaraan terhalang bodi truk besar.
  3. Merumuskan perhitungan metrik turunan emisi gas buang ilustratif:
     $$E_{CO_2} = 18 \times 150\text{ g} = 2.700\text{ g } (2,70\text{ kg } CO_2)$$
     beserta batasan ilmiahnya.
  4. Mengembangkan skrip otomatis evaluasi `evaluator_metrics.py`.
  5. Menjadi pembicara Segmen 5 pada video produk (menjelaskan hasil evaluasi, kasus sukses vs gagal, dan emisi $CO_2$).
* **Artefak yang Dihasilkan:** Berkas skrip `evaluator_metrics.py`, Tabel 1 Hasil Deteksi, Grafik Evaluasi, Naskah Bab 3, dan Rencana Perbaikan (*Next Improvement*).

---

### 5. Noval Bani Putra – Software Engineer
* **Fokus Utama:** Mengembangkan backend, antarmuka pengguna (UI Dashboard), integrasi model AI, dan demo produk.
* **Rincian Tanggung Jawab & Kontribusi:**
  1. Membangun aplikasi web dashboard interaktif bertema modern *Command Center* menggunakan Streamlit (`app_dashboard.py`).
  2. Mengimplementasikan arsitektur **pemisahan AI Processing Worker dari Dashboard** (komunikasi asinkron via berkas state JSON) untuk menjamin latensi rendah (42 ms) dan mencegah *UI freeze*.
  3. Membangun 4 panel utama dashboard: **Panel Quality**, **Panel Video**, **Panel Summary**, dan **Panel Controls**.
  4. Memprogram interaktivitas operasional nyata pada tombol **Start, Pause, dan Reset**, serta penggeser garis hitung (*line Y-slider*).
  5. Mengimplementasikan fitur penanganan kamera putus (*Handling a Failed Source*) dengan status *graceful degradation* tanpa membuat aplikasi crash.
  6. Menyiapkan skrip runner portabel 1-klik (`JALANKAN_DASHBOARD.bat`, `run_dashboard.ps1`, `INSTALL_DEPENDENCIES.bat`).
  7. Menjadi pembicara Segmen 4 pada video produk (mendemonstrasikan langsung dashboard dan uji kamera gagal).
* **Artefak yang Dihasilkan:** Berkas `app_dashboard.py`, `JALANKAN_DASHBOARD.bat`, `INSTALL_DEPENDENCIES.bat`, `runtime_dashboard_state.json`, dan Naskah Bab 3.3.

---

## 3. LEMBAR PENGESAHAN KONTRIBUSI ANGGOTA

Dengan ini seluruh anggota menyatakan telah berkontribusi aktif dan memahami keseluruhan alur sistem dari hulu ke hilir (*end-to-end*):

| No | Nama Anggota | Peran (Role) | Tanda Tangan |
|:---:|:---|:---|:---:|
| 1 | **Heru Nurwaskitho Aji** | Project Manager | .................... |
| 2 | **Fulvian Faros Perdana** | Dataset Engineer | .................... |
| 3 | **Nouvaly Zahran** | AI Engineer | .................... |
| 4 | **Andrew Setiawan** | Data Scientist | .................... |
| 5 | **Noval Bani Putra** | Software Engineer | .................... |
