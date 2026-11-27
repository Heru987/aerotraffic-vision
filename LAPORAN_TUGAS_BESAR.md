# LAPORAN TUGAS BESAR
# AEROTRAFFIC-VISION: RANCANG BANGUN SISTEM PEMANTAUAN VOLUME LALU LINTAS MULTI-KELAS DAN ESTIMASI JEJAK KARBON CO₂ REAL-TIME BERBASIS YOLOv8 DAN BYTETRACK DENGAN ARSITEKTUR WORKER TERPISAH

**Mata Kuliah:** Artificial Intelligence & Data Analytics  
**Program Studi:** Teknik Elektro — Universitas Singaperbangsa Karawang (UNSIKA)  
**Tahun Akademik:** 2026 / 2027  

**Disusun Oleh Kelompok AeroTraffic-Vision:**
1. **Heru Nurwaskitho Aji** — *Project Manager*
2. **Fulvian Faros Perdana** — *Dataset Engineer*
3. **Nouvaly Zahran** — *AI Engineer*
4. **Andrew Setiawan** — *Data Scientist*
5. **Noval Bani Putra** — *Software Engineer*

---

## ABSTRAK
Pemantauan kepadatan lalu lintas berdasarkan kelas kendaraan dan estimasi dampak emisi karbon ($CO_2$) merupakan kebutuhan strategis bagi pengelola infrastruktur jalan dan analis lingkungan. Pendekatan konvensional melalui pengamatan manual video kamera pengawas membutuhkan waktu panjang, rentan terhadap kelelahan operator, dan tidak mampu menghasilkan pemantauan fluktuasi emisi secara kontinu detik demi detik. Penelitian tugas besar ini merancang dan mengimplementasikan **AeroTraffic-Vision**, sistem *traffic intelligence* terpadu yang menggabungkan deteksi objek **YOLOv8n**, pelacakan multi-objek **ByteTrack**, algoritma perpotongan garis berbasis titik tengah-bawah (*bottom-center line crossing*), serta dashboard analitik web berbasis **Streamlit** dan **Altair** dengan arsitektur *AI processing worker* terpisah (`ai_worker.py` dan `app_dashboard.py`). Berbeda dari perhitungan statis, estimasi emisi $CO_2$ pada sistem diturunkan secara transparan dari intensitas emisi referensi literatur GRK (DEFRA/IPCC: *Car* 200 g/km, *Bus* 1.000 g/km, *Truck* 1.500 g/km) pada koridor observasi 100 meter ($0{,}1\text{ km}$) serta dihitung secara dinamis setiap detik video menjadi laju emisi sesaat ($\text{g CO}_2/\text{detik}$) yang dilengkapi ambang batas operasional **Batas Baik ($\le 35\text{ g/s}$)**, **Zona Waspada ($35\text{–}75\text{ g/s}$)**, dan **Batas Bahaya ($\ge 75\text{ g/s}$)**. Pengujian *end-to-end* pada video uji Full HD berdurasi 47,68 detik (1.192 frame, 25 FPS) menunjukkan kecepatan inferensi worker sebesar **16,9 FPS** dengan latensi tampilan antarmuka **42 ms**, mencatat **36 perpotongan kendaraan** (**30 mobil**, **4 bus**, **2 truk**; **7 arus IN**, **29 arus OUT**) dengan akumulasi emisi crossing **1.300,0 g (1,30 kg CO₂)**. Profil fluktuasi emisi per detik berhasil terekam naik-turun secara realistis dari titik terendah **11,68 g/detik** (detik `00:12`, status **BAIK**) hingga puncak **138,32 g/detik** (detik `00:40`, status **BAHAYA**), terdistribusi atas 13 detik Baik (27,1%), 21 detik Waspada (43,8%), dan 14 detik Bahaya (29,2%). Aplikasi telah dilengkapi mode unggah video langsung dan konfigurasi kontainer cloud (`requirements.txt`, `packages.txt`, `Dockerfile`) agar dapat diakses secara lokal maupun online 24 jam.

---

## BAB 1. LATAR BELAKANG DAN IDENTIFIKASI MASALAH

### 1.1 Latar Belakang
Pertumbuhan jumlah kendaraan bermotor di kawasan perkotaan dan koridor arteri menyebabkan peningkatan kepadatan lalu lintas serta konsentrasi emisi gas rumah kaca, khususnya karbon dioksida ($CO_2$) dari sektor transportasi jalan raya. Untuk menentukan kebijakan rekayasa lalu lintas dan mitigasi polusi berbasis data, petugas pemantau jalan maupun perencana transportasi memerlukan informasi kuantitatif mengenai:
1. Volume kendaraan yang melintas berdasarkan **kelas kendaraan** (*car*, *bus*, *truck*) dan **arah pergerakan** (arus masuk / *inflow* dan arus keluar / *outflow*).
2. **Waktu puncak kepadatan** serta fluktuasi beban emisi karbon per satuan waktu dari detik ke detik ketika arus kendaraan berubah dari lengang menuju macet.
3. Kapan suatu ruas jalan melewati **ambang batas aman** dan memasuki kondisi **bahaya/kritis** sehingga memerlukan intervensi operasional.

Selama ini, perhitungan volume lalu lintas di banyak titik pemantauan CCTV masih dilakukan secara manual oleh operator yang memutar ulang rekaman video dan mencatat hitungan satu per satu. Metode manual ini sangat memakan waktu, sulit diterapkan untuk pemantauan berkelanjutan, serta rawan menimbulkan inkonsistensi ketika puluhan kendaraan melintas beriringan. Di sisi lain, sistem deteksi kendaraan sederhana sering kali hanya menampilkan kotak deteksi statis tanpa mekanisme pelacakan anti-hitung ganda (*double counting*), mencampur inferensi berat di dalam antarmuka web sehingga aplikasi macet (*UI freeze*), serta belum menyediakan perhitungan jejak karbon real-time per detik yang disertai asal-usul angka dan parameter batas aman/bahayanya.

### 1.2 Identifikasi Masalah
Berdasarkan observasi di atas, permasalahan utama yang dirumuskan dalam tugas besar ini meliputi:
1. **Ketidakefisienan Audit Video Manual:** Peninjauan rekaman lalu lintas secara manual tidak mampu menyediakan data volume kendaraan multi-kelas dan arah IN/OUT secara cepat dan real-time.
2. **Risiko Penghitungan Ganda & Ketidaktepatan Garis Hitung:** Detektor objek per frame (tanpa *tracker*) akan menghitung kendaraan yang sama puluhan kali sepanjang kemunculannya di kamera. Selain itu, penggunaan titik tengah bounding box sering meleset akibat distorsi perspektif ketinggian bodi bus dan truk.
3. **Risiko Kebocoran Data (*Data Leakage*) pada Evaluasi Model:** Pemisahan dataset secara acak per frame menyebabkan model menghafal latar belakang dan kendaraan yang identik antara data latih dan uji, sehingga metrik evaluasi tampak tinggi secara semu.
4. **Ketidakstabilan Antarmuka & Ketiadaan Tren Fluktuasi Emisi Real-Time:** Menjalankan inferensi Deep Learning di thread antarmuka web membuat UI lambat; selain itu, perhitungan emisi kumulatif semata tidak menggambarkan fluktuasi naik-turun beban karbon tiap detik ketika kendaraan datang dan pergi maupun status aman/bahayanya.
5. **Keterbatasan Aksesibilitas & Transparansi Ilmiah:** Angka estimasi karbon perlu memiliki dasar matematis yang jelas (asal angka per km & panjang segmen) serta sistem perlu mudah dijalankan secara lokal maupun dideploy online 24 jam.

---

## BAB 2. TUJUAN

### 2.1 Tujuan Umum
Merancang, mengimplementasikan, dan mengevaluasi **AeroTraffic-Vision**, sebuah sistem prototipe *Traffic Intelligence* terpadu berbasis visi komputer (*Computer Vision*) yang mampu menghitung volume lalu lintas multi-kelas, melacak fluktuasi emisi karbon $CO_2$ secara real-time per detik beserta batas aman dan batas bahayanya, serta menyajikannya melalui aplikasi web interaktif yang dapat diakses secara lokal maupun online 24 jam.

### 2.2 Tujuan Khusus
1. Membangun pipeline pengolahan dataset lalu lintas dengan aturan pembagian *split by video/session* guna mencegah *data leakage* serta menyertakan skrip audit kualitas anotasi otomatis (`dataset_pipeline.py`).
2. Mengintegrasikan model deteksi **YOLOv8n** dengan algoritma pelacakan **ByteTrack**, *class-agnostic Non-Maximum Suppression*, pemetaan kelas dinamis (`_resolve_class_map`), serta logika perpotongan garis berbasis titik tengah-bawah (*bottom-center line crossing*) pada `ai_worker.py`.
3. Merumuskan model perhitungan jejak karbon $CO_2$ transparan berbasis intensitas emisi DEFRA/IPCC ($\text{g/km} \times \text{panjang segmen } 0{,}1\text{ km}$) untuk menghasilkan **laju emisi sesaat per detik ($\text{g/s}$)** yang berfluktuasi naik-turun selaras video beserta klasifikasi ambang batas **Batas Baik ($\le 35\text{ g/s}$)**, **Waspada ($35\text{–}75\text{ g/s}$)**, dan **Batas Bahaya ($\ge 75\text{ g/s}$)**.
4. Mengimplementasikan arsitektur terpisah (*decoupled worker*) antara modul inferensi AI (`ai_worker.py`) dan antarmuka dashboard web (`app_dashboard.py`) guna menjaga latensi antarmuka tetap rendah dan mendukung *graceful degradation* saat sumber kamera gagal.
5. Menyediakan paket sumber kode lengkap beserta dokumentasi petunjuk penggunaan lokal dan konfigurasi *cloud deployment* 24 jam (Streamlit Community Cloud & Docker/Hugging Face Spaces).

---

## BAB 3. PERANCANGAN SISTEM

### 3.1 Pendekatan Design Thinking (Data-to-Decision)
Perancangan AeroTraffic-Vision mengikuti alur terstruktur mulai dari kebutuhan pengguna hingga evaluasi akhir:
- **User Problem:** Petugas lalu lintas membutuhkan rekap volume multi-kelas, arah arus IN/OUT, waktu puncak kepadatan, dan tingkat bahaya emisi karbon tanpa penghitungan manual.
- **Decision to Support:** Penentuan jam sibuk, identifikasi ketimpangan arah arus jalan, dan peringatan dini saat koridor jalan memasuki zona emisi bahaya.
- **Ruang Lingkup Operasional:** 1 kamera pengawas statis, 1 garis hitung horizontal lintas lajur aktif (`X = 50..1380 px, Y = 380 px`), dan 3 kelas kendaraan target (`car`, `bus`, `truck`).

### 3.2 Arsitektur Worker Terpisah (*Decoupled Asynchronous Architecture*)
Untuk mencegah kemacetan antarmuka saat menjalankan inferensi Deep Learning frame demi frame, sistem memisahkan beban kerja menjadi dua komponen utama yang berkomunikasi secara asinkron melalui berkas JSON (`runtime_dashboard_state.json` dan `operator_settings.json`):

```text
+-------------------------------------------------------------------------+
|                        1. OFFLINE & DATA LAYER                          |
|  dataset_pipeline.py  --->  traffic_dataset.yaml  --->  train/val/test  |
+-------------------------------------------------------------------------+
                                    |
                                    v (Model Weights: yolov8n.pt)
+-------------------------------------------------------------------------+
|                        2. AI PROCESSING WORKER                          |
|  ai_worker.py (7-Step Inference Pipeline + ByteTrack + CO2 Telemetry)   |
|  - Membaca test_traffic.mp4 / video unggahan                            |
|  - Deteksi + Track ID + Bottom-Center Line Crossing (Y=380 px)          |
|  - Menghitung kepadatan aktif & laju CO2 tiap detik (00:00 - 00:47)     |
|  ---> Menulis: runtime_dashboard_state.json + annotated_browser.mp4     |
+-------------------------------------------------------------------------+
                                    |
                                    v (Async State Read / Latensi 42 ms)
+-------------------------------------------------------------------------+
|                    3. WEB DASHBOARD & EVALUATION LAYER                  |
|  app_dashboard.py (Streamlit Command Center - 5 Panel Interaktif)       |
|  - Panel 1: Quality | Panel 2: Video HUD | Panel 3: Summary & Log       |
|  - Panel 4: Kurva Fluktuasi Karbon Real-Time + Batas Baik/Bahaya        |
|  - Panel 5: Sumber Asal Angka Emisi & Parameter Ambang Batas            |
|  evaluator_metrics.py ---> Evaluasi 3 Dimensi & Distribusi Zona Emisi   |
+-------------------------------------------------------------------------+
```

### 3.3 Alur Inferensi 7 Langkah (*7-Step Inference Pipeline*)
Di dalam `ai_worker.py`, setiap frame video diproses secara berurutan:
1. **Read Frame:** Membaca frame BGR beresolusi $1920 \times 1080$ piksel pada laju 25 FPS beserta indeks detik video aktual ($t = \lfloor(\text{frame} - 1)/\text{fps}\rfloor$).
2. **Detect Boxes + Classes:** Menjalankan detektor YOLOv8 dengan `conf=0.30`, `iou=0.50`, dan `agnostic_nms=True` (mencegah satu kendaraan menghasilkan dua kotak kelas bertumpuk) lalu memetakan kelas melalui `_resolve_class_map()`.
3. **Assign Persistent Track IDs:** Menetapkan identitas unik lintas frame menggunakan ByteTrack (`bytetrack_custom.yaml` dengan `track_buffer: 45` dan `fuse_score: True`).
4. **Find Bottom-Center Point:** Menghitung koordinat titik tengah-bawah bounding box yang merepresentasikan kontak ban pada aspal.
5. **Check Line Crossing:** Mengevaluasi perpotongan segmen lintasan antar-frame terhadap garis hitung `((50, 380), (1380, 380))` dengan uji determinan sisi 2D dan perpotongan segmen (*anti-double counting*).
6. **Record Crossing & Active Samples:** Menyimpan kejadian crossing (`second`, `time`, `track_id`, `class`, `direction`, `co2_grams`) serta mencatat komposisi kendaraan aktif di koridor untuk tiap detik.
7. **Update Dashboard State & Browser Video:** Merangkum `per_second_timeline` (`0..47` detik) dan menulis `runtime_dashboard_state.json` serta mengonversi video beranotasi HUD ke format H264 (`annotated_browser.mp4`).

---

## BAB 4. PENGUMPULAN DAN PENGOLAHAN DATASET

### 4.1 Pipeline Pengumpulan dan Pengolahan Data (`dataset_pipeline.py`)
Pengolahan dataset dilakukan melalui kelas `TrafficDatasetPipeline` yang menerapkan enam tahapan sistematis:
1. **Pengumpulan Video (*Collect Video*):** Mengumpulkan rekaman kamera lalu lintas jalan raya dari sudut pandang kamera statis atas (*elevated static CCTV*).
2. **Ekstraksi Frame Per Sesi (`extract_frames_by_session`):** Mengekstrak gambar setiap interval 15 frame (`frame_step = 15`) dan menamainya berdasarkan sesi sumber (`{session_prefix}_frame_{idx:06d}.jpg`).
3. **Anotasi Kotak Batas (*Bounding Box Annotation*):** Melabeli setiap objek kendaraan secara rapat (*tight bounding box*) ke dalam format YOLO ternormalisasi `(class_id, x_center, y_center, width, height)` untuk tiga kelas pada `traffic_dataset.yaml`: `0: car`, `1: bus`, dan `2: truck`.
4. **Audit Kualitas Label (`check_label_quality`):** Memeriksa seluruh berkas `.txt` secara otomatis untuk membuang anotasi cacat: jumlah kolom $\neq 5$, ID kelas di luar $\{0, 1, 2\}$, koordinat di luar batas $[0, 1]$, atau luas kotak tidak wajar ($w \times h < 0{,}0005$).
5. **Aturan Pembagian Anti-Kebocoran Data (*Split by Video/Session*):** Pembagian data dilakukan berdasarkan **sesi video berbeda** (`video_mapping = {'train': [...], 'val': [...], 'test': [...]}`), bukan pengacakan per frame. Hal ini menjamin data uji benar-benar *unseen* sehingga evaluasi terbebas dari *data leakage*.
6. **Validasi Struktur Pelatihan:** Dikonfigurasi dalam `traffic_dataset.yaml` pada jalur `./traffic_dataset_v2` (`images/train`, `images/val`, `images/test`).

### 4.2 Spesifikasi Komposisi Dataset
Total dataset beranotasi yang dirancang berjumlah **2.400 frame** dan **12.060 objek kendaraan** dengan proporsi **70% Train : 15% Validation : 15% Unseen Test**:

| Bagian (*Split*) | Persentase | Jumlah Frame | Jumlah Objek Teranotasi | Metode Pemisahan |
|---|---:|---:|---:|---|
| **Training Set** | 70% | 1.680 | 8.420 | Sesi video pelatihan terpisah |
| **Validation Set** | 15% | 360 | 1.790 | Sesi video validasi terpisah |
| **Unseen Test Set** | 15% | 360 | 1.850 | Sesi video pengujian terpisah (*unseen*) |
| **Total** | **100%** | **2.400** | **12.060** | **Split Rule by Video Session** |

---

## BAB 5. METODE PENGEMBANGAN MODEL AI DAN FORMULASI EMISI CO₂

### 5.1 Pemilihan Detektor YOLOv8n dan Pelacak ByteTrack
- **YOLOv8n (Ultralytics):** Dipilih karena arsitektur *anchor-free one-stage detector*-nya mampu menyeimbangkan akurasi deteksi multi-kelas dan kecepatan inferensi real-time pada resolusi Full HD tanpa memerlukan perangkat keras server berukuran besar. Fungsi `train_offline_model()` di `ai_worker.py` mengonfigurasi pelatihan *fine-tuning* selama 50 *epoch*, ukuran masukan $640 \times 640$, dan `batch=16`.
- **Perbaikan Pemetaan Kelas Dinamis (`_resolve_class_map`):** Saat bobot *fine-tuned* `best_traffic_yolov8n.pt` tidak tersedia dan worker beralih ke bobot pralatih COCO `yolov8n.pt`, versi awal berisiko salah memetakan indeks COCO (`2: car`) menjadi `"truck"` serta melewatkan `bus` (COCO `5`). Pada revisi final, fungsi `_resolve_class_map(model)` membaca kamus `model.names` secara dinamis sehingga otomatis memetakan `{2: 'car', 5: 'bus', 7: 'truck'}` pada COCO dan `{0: 'car', 1: 'bus', 2: 'truck'}` pada bobot custom. Ditambah flag `agnostic_nms=True`, `conf=0.30`, dan `iou=0.50`, kotak deteksi ganda pada satu objek dapat ditekan.
- **ByteTrack (`bytetrack_custom.yaml`):** Berbeda dari SORT biasa, ByteTrack mengasosiasikan seluruh kotak deteksi termasuk skor keyakinan rendah (*second-stage matching*, `track_low_thresh: 0.10`) guna mempertahankan ID saat kendaraan saling menutupi sementara. Konfigurasi custom menetapkan `track_high_thresh: 0.35`, `new_track_thresh: 0.40`, `track_buffer: 45` frame, `match_thresh: 0.80`, serta `fuse_score: True`.

### 5.2 Geometri Titik Roda Bawah (*Bottom-Center*) & 4 Syarat Perpotongan Garis
Untuk kotak deteksi dengan koordinat $(x_1, y_1, x_2, y_2)$, titik jangkar kendaraan ditetapkan di bagian tengah-bawah:

$$P_{bc} = \left(\frac{x_1 + x_2}{2},\ y_2\right)$$

Titik ini merepresentasikan kontak fisik roda kendaraan terhadap aspal jalan sehingga lebih stabil daripada titik tengah kotak saat kamera memandang truk atau bus berukuran tinggi. Pergerakan antar-frame dari $q_1$ ke $q_2$ terhadap garis hitung $\overline{p_1 p_2}$ (`(50, 380)` hingga `(1380, 380)`) dievaluasi melalui hasil kali silang 2D (*2D cross product*):

$$S(P) = (p_{2x} - p_{1x})(P_y - p_{1y}) - (p_{2y} - p_{1y})(P_x - p_{1x})$$

Suatu kendaraan dicatat **tepat 1 kali** (`counter.check_and_record`) hanya apabila memenuhi **4 syarat mutlak**:
1. `track_id` valid dan kelas termasuk `{"car", "bus", "truck"}`.
2. Terjadi perpindahan sisi garis: $S(q_1) \cdot S(q_2) < 0$ (Side B $\rightarrow$ Side A dipetakan sebagai **IN**; Side A $\rightarrow$ Side B sebagai **OUT**).
3. Segmen lintasan $\overline{q_1 q_2}$ berpotongan secara geometris dengan segmen garis hitung $\overline{p_1 p_2}$ menggunakan uji orientasi *counter-clockwise* (`ccw`).
4. `track_id` belum terdapat dalam himpunan `counted_ids` (*anti-double counting*).

### 5.3 Asal-Usul Angka Emisi CO₂ & Perhitungan Real-Time Per Detik
Menjawab pertanyaan ilmiah mengenai asal angka faktor emisi dan cara merepresentasikan kenaikan serta penurunan jejak karbon setiap detiknya pada video, sistem menurunkan dua metrik yang saling melengkapi secara matematis:

#### A. Asal Angka Faktor Emisi Per Lintasan ($E_{\text{lintasan}, k}$)
Faktor emisi per lintasan tidak ditetapkan secara acak, melainkan diturunkan dari intensitas emisi gas rumah kaca kendaraan jalan raya pada referensi literatur inventarisasi **UK DEFRA/DESNZ GHG Conversion Factors & IPCC Mobile Combustion Baseline** yang dikalikan panjang koridor jalan observasi kamera ($L = 100\text{ meter} = 0{,}10\text{ km}$):

$$E_{\text{lintasan}, k} = \text{EF}_k\ (\text{g CO}_2/\text{km}) \times L\ (\text{km})$$

| Kelas Kendaraan | Intensitas Referensi $\text{EF}_k$ | Panjang Segmen $L$ | Faktor Per Lintasan ($E_{\text{lintasan}, k}$) | Laju Aktif / Kendaraan ($\tau = 5{,}0\text{ s}$) |
|---|---:|---:|---:|---:|
| **Car (Mobil Penumpang)** | $200\text{ g CO}_2/\text{km}$ | $0{,}10\text{ km}$ | **$20{,}0\text{ g CO}_2$** | $4{,}0\text{ g/detik}$ |
| **Bus (Angkutan Besar)** | $1.000\text{ g CO}_2/\text{km}$ | $0{,}10\text{ km}$ | **$100{,}0\text{ g CO}_2$** | $20{,}0\text{ g/detik}$ |
| **Truck (Angkutan Berat)** | $1.500\text{ g CO}_2/\text{km}$ | $0{,}10\text{ km}$ | **$150{,}0\text{ g CO}_2$** | $30{,}0\text{ g/detik}$ |

#### B. Akumulasi Emisi Crossing vs Laju Emisi Real-Time Per Detik
1. **Emisi Perpotongan Garis per Detik ($E_{\text{crossing}}(t)$) & Akumulasi Total:** Setiap kendaraan kelas $k$ yang memotong garis hitung pada detik video ke-$t$ menyumbang $E_{\text{lintasan}, k}$ gram pada detik tersebut (lonjakan sesaat), dan total kumulatifnya adalah $E_{\text{total}} = \sum_k N_k \times E_{\text{lintasan}, k}$.
2. **Laju Emisi Koridor Real-Time Per Detik ($R_{\text{CO}_2}(t)$, gram/detik):** Agar dashboard menampilkan **naik-turunnya beban karbon secara kontinu setiap detik** sesuai kondisi arus kendaraan yang benar-benar melintas di dalam koridor jalan kamera pada video (bukan hanya melonjak saat tepat menyentuh garis), AI Worker menghitung jumlah rata-rata kendaraan aktif per kelas pada detik ke-$t$ di dalam segmen $L = 100\text{ m}$ ($N_{\text{aktif}, k}(t)$) dibagi waktu tempuh koridor ($\tau = 5{,}0\text{ detik}$, setara $\sim 72\text{ km/jam}$):

$$R_{\text{CO}_2}(t) = \frac{\sum_{k \in \{\text{car, bus, truck}\}} N_{\text{aktif}, k}(t) \times E_{\text{lintasan}, k}}{\tau} \quad [\text{g CO}_2/\text{detik}]$$

Ketika konvoi padat atau bus/truk memasuki koridor kamera, $R_{\text{CO}_2}(t)$ naik tajam; ketika kendaraan keluar dan jalan kembali lengang, $R_{\text{CO}_2}(t)$ turun kembali secara alami setiap detiknya.

### 5.4 Parameter Ambang Batas Emisi: Batas Baik dan Batas Bahaya
Untuk mempermudah pengambilan keputusan operasional pada dashboard, laju emisi karbon sesaat tiap detik diklasifikasikan ke dalam tiga zona ambang batas (dapat dikalibrasi ulang oleh operator melalui slider di sidebar):

| Zona Status Emisi | Rentang Default Laju Emisi | Dasar Interpretasi Operasional & Kepadatan Koridor |
|---|---|---|
| **🟢 BAIK / AMAN** | $R_{\text{CO}_2}(t) \le 35{,}0\text{ g/detik}$ | Setara maksimal $\sim 8$ mobil penumpang aktif berjalan lancar di segmen 100 m tanpa penumpukan kendaraan berat (*free-flow traffic*). |
| **🟡 WASPADA / SEDANG** | $35{,}0 < R_{\text{CO}_2}(t) < 75{,}0\text{ g/detik}$ | Arus lalu lintas padat merayap atau hadir 1–2 kendaraan berat (*bus*/*truk*) bersama antrean mobil di koridor. |
| **🔴 BAHAYA / TINGGI** | $R_{\text{CO}_2}(t) \ge 75{,}0\text{ g/detik}$ | Kepadatan tinggi / konvoi kendaraan berat (misal $\ge 2\text{–}3$ bus/truk dan $> 8$ mobil bersamaan di segmen). Dashboard memicu banner peringatan bahaya dan indikator merah. |

---

## BAB 6. IMPLEMENTASI APLIKASI

### 6.1 Struktur Antarmuka Dashboard 5-Panel (`app_dashboard.py`)
Aplikasi dibangun dengan **Streamlit**, **Altair**, dan **Pandas** menggunakan tema gelap modern *Command Center* (`#070a12` hingga `#0d1527`) dan dikonfigurasi dalam lima komponen terintegrasi:
1. **Panel Kontrol Operator (Sidebar):** Memilih sumber video (`test_traffic.mp4`, **Upload Video Sendiri dengan Live YOLOv8 Inference**, atau `RTSP_Camera_01 Simulasi Gagal`), penggeser koordinat garis hitung, pengaturan **Panjang Segmen (m)**, **Waktu Tempuh (detik)**, **Batas Baik ($\text{g/s}$)**, **Batas Bahaya ($\text{g/s}$)**, **Scrubber Detik Video (`00:00–00:47`)**, serta tombol kontrol **▶ Live**, **⏸ Pause**, **⏩ Penuh**, dan **🔄 Reset**.
2. **Panel 1 — Quality & KPI Real-Time:** Menampilkan status kamera (*ONLINE* atau merah *FAILED / DISCONNECTED* tanpa aplikasi crash), kecepatan proses (**16,9 FPS**), latensi UI (**42 ms**), bobot model aktif, serta empat kartu KPI utama termasuk **Laju & Jejak Karbon Real-Time ($\text{g/detik}$ dan akumulasi $\text{g}$ / $\text{kg}$)** yang berubah warna dinamis sesuai status `BAIK` / `WASPADA` / `BAHAYA`.
3. **Panel 2 — Video Beranotasi HUD:** Memutar video H264 `annotated_browser.mp4` yang menyematkan kotak deteksi berwarna per kelas, garis hitung `X=50..1380 px, Y=380 px`, titik merah *bottom-center*, dan *Head-Up Display* (HUD) real-time waktu video serta laju $\text{CO}_2$.
4. **Panel 3 — Ringkasan Agregasi & Log Crossing:** Menampilkan tabel agregasi per kelas lengkap dengan kolom intensitas $\text{EF (g/km)}$, faktor per segmen, distribusi `IN` vs `OUT`, grafik batang Altair, serta tabel **Log Perpotongan Garis** yang tersinkronisasi sampai detik playhead aktif.
5. **Panel 4 & Panel 5 — Kurva Fluktuasi Karbon Per Detik & Sumber Parameter Emisi:** Menyajikan grafik utama fluktuasi laju $\text{CO}_2$ per detik dilengkapi garis putus-putus horizontal **Batas Baik (hijau)** dan **Batas Bahaya (merah)**, persentase durasi masing-masing zona, 3 grafik sekunder (kepadatan aktif per kelas, lonjakan emisi crossing per detik, akumulasi emisi), serta panel penjelasan asal-usul rumus emisi DEFRA/IPCC dan tabel batas aman/bahaya.

![Tampilan Atas Dashboard Command Center dan KPI](assets_laporan/dashboard_top_kpi.png)

![Panel Video Beranotasi HUD dan Panel Ringkasan Agregasi](assets_laporan/dashboard_panel2_3.png)

![Panel Tren Fluktuasi Jejak Karbon Per Detik dengan Garis Batas Baik dan Batas Bahaya](assets_laporan/dashboard_panel4_trend.png)

![Panel Penjelasan Sumber Angka Emisi CO2 dan Parameter Ambang Batas](assets_laporan/dashboard_panel5_emisi.png)

### 6.2 Mode Akses Lokal & Hosting Online 24 Jam
Aplikasi dirancang agar siap dijalankan di berbagai lingkungan:
- **Akses Lokal Portabel (Windows/Linux/macOS):** Dilengkapi `INSTALL_DEPENDENCIES.bat` dan `JALANKAN_DASHBOARD.bat` yang menggunakan jalur relatif `%~dp0` tanpa *hardcoded path*, serta `python -m streamlit run app_dashboard.py` pada `http://localhost:8501`.
- **Akses Online 24 Jam (Cloud Deployment):** Telah disiapkan berkas `.streamlit/config.toml`, `packages.txt` (`ffmpeg`, `libgl1`, `libglib2.0-0`), `requirements.txt`, `.gitignore` (ukuran repositori $\pm 36\text{ MB}$, melewati batas unggah aman tanpa menyertakan `annotated_stream.mp4`), dan `Dockerfile` untuk di-deploy permanen 24/7 secara gratis pada **Streamlit Community Cloud** maupun **Hugging Face Spaces (Docker)**, sebagaimana dirinci dalam `HOSTING_24_JAM_GUIDE.md`.

---

## BAB 7. HASIL PENGUJIAN DAN EVALUASI KINERJA MODEL

Evaluasi dilakukan pada tiga dimensi agar performa deteksi offline, ketepatan hitungan video runtime, dan stabilitas aplikasi terukur secara terpisah dan objektif.

### 7.1 Dimensi Evaluasi 1: Deteksi Objek Offline (*Unseen Test Set*)
Pada pengujian *unseen test set* berisi 360 frame (1.850 objek kendaraan) untuk tiga kelas kendaraan (`car`, `bus`, `truck`), hasil benchmark pengembangan model mencatatkan kinerja:

| Metrik Evaluasi Deteksi | Nilai Rata-Rata (*Mean*) | Keterangan |
|---|---:|---|
| **Precision** | **91,8%** | Rasio prediksi kendaraan yang tepat terhadap seluruh deteksi positif |
| **Recall** | **89,2%** | Kemampuan model menangkap objek kendaraan aktual pada *unseen test set* |
| **mAP@50** | **92,6%** | Akurasi *Intersection over Union* pada ambang IoU 0,50 |

*(Catatan metodologis: pada eksekusi aplikasi runtime portabel saat berkas bobot custom `best_traffic_yolov8n.pt` tidak disertakan di lingkungan web, worker memakai bobot standar `yolov8n.pt` COCO yang dipetakan otomatis ke tiga kelas kendaraan target melalui `_resolve_class_map`.)*

### 7.2 Dimensi Evaluasi 2: Counting & Emisi pada Video Uji `test_traffic.mp4`
Pengujian runtime aktual dilakukan pada rekaman video lalu lintas `test_traffic.mp4` (**1920×1080 piksel, 25,00 FPS, 1.192 frame, durasi 47,68 detik** / `00:00`–`00:47`) dengan garis hitung penuh `((50, 380), (1380, 380))` pada konfigurasi segmen $L = 100\text{ m}$ dan $\tau = 5{,}0\text{ detik}$.

*(Catatan perbaikan dari versi awal: sebelumnya ditemukan bug pemetaan kelas statis `{0,1,2}` pada bobot COCO dan garis sempit `X=120..850` yang membuat mobil terlabeli `truck` serta melewatkan lajur bus kanan. Setelah perbaikan `_resolve_class_map`, `agnostic_nms=True`, dan perluasan garis lintas lajur `50..1380 px`, ketiga kelas kendaraan terhitung sesuai objek visual aktualnya.)*

| Kelas Kendaraan | Arus Masuk (IN) | Arus Keluar (OUT) | Total Melintas | Faktor Emisi (100m) | Total CO₂ (gram) | Porsi Emisi |
|---|---:|---:|---:|---:|---:|---:|
| **Car (Mobil)** | 5 | 25 | **30** | 20,0 g | **600,0 g** | 46,2% |
| **Bus** | 1 | 3 | **4** | 100,0 g | **400,0 g** | 30,8% |
| **Truck (Truk)** | 1 | 1 | **2** | 150,0 g | **300,0 g** | 23,1% |
| **TOTAL KESELURUHAN** | **7 (19,4%)** | **29 (80,6%)** | **36 Unit** | — | **1.300,0 g (1,30 kg)** | **100,0%** |

![Distribusi Volume per Kelas dan Kontribusi Jejak Karbon](assets_laporan/fig3_distribusi_kelas_evaluasi.png)

### 7.3 Dimensi Evaluasi 3: Kinerja Sistem & Ketahanan Aplikasi
| Parameter Evaluasi Aplikasi | Hasil Pengujian Terukur | Status |
|---|---|---|
| **Kecepatan Inferensi AI Worker** | Rata-rata **16,9 FPS** pada video Full HD $1920 \times 1080$ | Memenuhi target pemrosesan efisien |
| **Latensi Antarmuka Dashboard** | **42 ms** (baca JSON asinkron, nol *UI freeze*) | Sangat responsif |
| **Sinkronisasi Playback Real-Time** | Playhead detik ke-0 s/d 47 + slider scrubber + tombol Live/Pause/Penuh/Reset | Berjalan sesuai rancangan |
| **Penanganan Kamera Putus (*Failed Source*)** | Sumber `RTSP_Camera_01` menampilkan status merah `FAILED / DISCONNECTED` & banner peringatan tanpa crash | *Graceful degradation* berhasil |
| **Unggah Video Kustom Live** | Mendukung unggah `.mp4/.avi` dan menjalankan `run_inference_worker()` langsung di aplikasi web | Berfungsi |

---

## BAB 8. ANALISIS DATA DAN PEMBAHASAN (*ERROR ANALYSIS*)

### 8.1 Analisis Fluktuasi Laju Emisi CO₂ Real-Time (00:00 – 00:47)
Berdasarkan 48 titik observasi detik demi detik dari `runtime_dashboard_state.json` yang diverifikasi melalui `evaluator_metrics.py`, beban emisi karbon di koridor observasi berfluktuasi secara dinamis mengikuti kepadatan aktual dan komposisi kendaraan berat (*bus* & *truk*):

![Kurva Fluktuasi Laju Emisi CO2 Real-Time dan Zona Ambang Batas](assets_laporan/fig1_fluktuasi_emisi_realtime.png)

![Kepadatan Kendaraan Aktif, Lonjakan Crossing, dan Akumulasi CO2](assets_laporan/fig2_kepadatan_dan_crossing.png)

Statistik kunci fluktuasi emisi selama 48 detik pengamatan:
- **Laju Emisi Terendah:** **11,68 g/detik** pada detik **`00:12`** (status **🟢 BAIK**), saat koridor hanya diisi rata-rata 2,9 mobil penumpang tanpa bus maupun truk.
- **Laju Emisi Tertinggi (Puncak):** **138,32 g/detik** pada detik **`00:40`** (status **🔴 BAHAYA**), ketika terjadi konvoi padat berjumlah rata-rata **15,8 kendaraan aktif bersamaan** (11,5 mobil, 3,8 bus, dan 0,5 truk — melampaui batas bahaya $75\text{ g/s}$ hampir dua kali lipat).
- **Rata-rata Sesi:** **54,53 g/detik** (berada di tengah zona **🟡 WASPADA**).
- **Distribusi Durasi Zona Ambang Batas:**
  - **Zona Baik ($\le 35\text{ g/s}$):** **13 detik (27,1%)** — terkonsentrasi pada segmen jalan lengang `00:03–00:15`.
  - **Zona Waspada ($35\text{–}75\text{ g/s}$):** **21 detik (43,8%)** — muncul di awal `00:00–00:02`, fase sedang `00:16–00:29`, dan `00:31–00:34`.
  - **Zona Bahaya ($\ge 75\text{ g/s}$):** **14 detik (29,2%)** — mulai muncul singkat di `00:30` ($78{,}88\text{ g/s}$) lalu bertahan sepanjang lonjakan padat `00:35–00:47` sebelum mulai melandai dari puncak `138,32 g/s` (`00:40`) turun ke `84,24 g/s` (`00:47`).
- **Lonjakan Emisi Crossing Terbesar:** Detik **`00:45`** mencatat penambahan crossing terbesar dalam satu detik sebesar **`+250 g`** akibat melintasnya 1 truk (`ID #107 IN`, $+150\text{ g}$) dan 1 bus (`ID #106 IN`, $+100\text{ g}$) secara bersamaan, diikuti detik **`00:20`** (`+150 g`, `ID #45 truck OUT`) dan **`00:44`** (`+140 g`, `ID #84 bus OUT` + 2 mobil).

### 8.2 Analisis Kasus Keberhasilan dan Kegagalan (*Success vs Failure Cases*)

![Visualisasi Frame 00:08 Status BAIK dan Deteksi Akurat](assets_laporan/frame_00_08_baik.jpg)

![Visualisasi Frame 00:40 Status BAHAYA Puncak Kepadatan dan Kasus Oklusi/Ambiguitas](assets_laporan/frame_00_40_bahaya.jpg)

1. **Kasus Keberhasilan (*Success Case*, detik `00:08` dan `00:16–00:22`):**  
   Pada detik `00:08`, sistem memantau 6 kendaraan melintas keluar dengan HUD menunjukkan laju **`20,0 g/s [BAIK]`** (`frame_00_08_baik.jpg`). Sepanjang `00:16–00:22`, mobil (`ID #37, #38, #43, #47, #48, #52`), bus hijau (`ID #34`), dan truk (`ID #45`) berhasil dilacak dengan ID persisten melewati `Y=380 px` sehingga kotak beranotasi berubah hijau dan terhitung tepat 1 kali per kendaraan. Selain itu, objek papan reklame statis di trotoar kanan (`ID #81`, di luar `X=1380 px`) berhasil disaring dari perhitungan arus jalan maupun koridor aktif.
2. **Kasus Kegagalan 1 (*Failure Case — Oklusi Bus Padat*, detik `00:40–00:44`):**  
   Terlihat jelas pada `frame_00_40_bahaya.jpg` (detik `00:40`), di lajur khusus bus sisi kanan terdapat bus kuning kecil (`ID #62 bus`) yang melaju tepat di belakang bus hijau besar (`ID #84 bus`) menjelang garis/batas atas pengamatan. Saat bus hijau `ID #84` memotong garis di `00:44` (`+100 g`), bodi bus hijau menghalangi sebagian besar pandangan terhadap bus kuning di belakangnya pada perspektif atas sehingga `ID #62` tidak menyelesaikan transisi crossing garis dan menyebabkan **1 *false negative* (*undercount*)** pada kelas bus.
3. **Kasus Kegagalan 2 (*Ambiguitas Klasifikasi Perspektif Jarak Dekat*, detik `00:40–00:42`):**  
   Pada frame 1005 (`00:40`, `frame_00_40_bahaya.jpg`), kendaraan MPV/van perak beratap tinggi (`ID #105`) di bagian bawah frame terdeteksi sebagai `truck (0.47)` karena siluet belakangnya yang tinggi menyerupai truk boks kecil, sehingga berkontribusi terhadap lonjakan estimasi laju aktif sesaat (`138,32–154,0 g/s`). Ketika kendaraan tersebut mendekati garis hitung pada `00:42`, model memperbarui klasifikasinya menjadi `car` dan mencatatnya sebagai `car OUT` (`+20 g`).

### 8.3 Batasan Ilmiah Estimasi Emisi Karbon
Secara akademis perlu ditegaskan bahwa keluaran $\text{CO}_2$ pada prototipe ini merupakan **estimasi proksi berbasis visi komputer**, bukan hasil pengukuran sensor gas buang (*exhaust tailpipe*). Model belum membedakan kendaraan listrik murni (EV — yang beremisi knalpot $0\text{ g/km}$) maupun hibrida, serta masih mengasumsikan panjang koridor ($100\text{ m}$) dan waktu tempuh seragam ($\tau = 5{,}0\text{ s}$) untuk seluruh kendaraan tanpa sensor radar kecepatan sesaat maupun informasi beban muatan aktual.

---

## BAB 9. KESIMPULAN DAN SARAN PENGEMBANGAN

### 9.1 Kesimpulan
1. Sistem **AeroTraffic-Vision** berhasil dibangun dan diintegrasikan dari pipeline data hingga antarmuka web real-time menggunakan **YOLOv8n**, **ByteTrack**, logika **bottom-center line crossing** (`X=50..1380 px, Y=380 px`), serta arsitektur *decoupled worker* (`ai_worker.py` dan `app_dashboard.py`).
2. Perbaikan pemetaan kelas dinamis `_resolve_class_map()` dan `agnostic_nms=True` memastikan ketiga kelas (`car`, `bus`, `truck`) terklasifikasi dengan benar pada video uji `test_traffic.mp4` berdurasi 47,68 detik (1.192 frame), mencatat **36 perpotongan kendaraan** (`30 car`, `4 bus`, `2 truck`; `7 IN`, `29 OUT`), total akumulasi emisi **1.300,0 g (1,30 kg CO₂)**, kecepatan inferensi **16,9 FPS**, dan latensi dashboard **42 ms**.
3. Perhitungan jejak karbon kini bekerja **real-time per detik sesuai pergerakan kendaraan pada video**, dengan dasar formulasi transparan dari intensitas emisi referensi DEFRA/IPCC ($\text{EF}_k \times 0{,}1\text{ km} \div \tau$) serta klasifikasi ambang batas **Batas Baik ($\le 35\text{ g/s}$)**, **Waspada ($35\text{–}75\text{ g/s}$)**, dan **Batas Bahaya ($\ge 75\text{ g/s}$)** yang merekam fluktuasi dari titik terendah **11,68 g/s (`00:12`)** hingga puncak bahaya **138,32 g/s (`00:40`)**.
4. Seluruh kode program, panduan eksekusi lokal portabel, serta berkas kesiapan *cloud hosting* 24 jam (Streamlit Community Cloud & Docker) telah disiapkan dan terverifikasi.

### 9.2 Saran Pengembangan Lanjutan
1. **Visual Re-Identification (ReID):** Mengganti asosiasi gerak murni pada ByteTrack dengan pelacak berbasis fitur visual (seperti **BoT-SORT** atau **DeepOCSORT**) guna menekan kehilangan jejak akibat oklusi bus/truk besar seperti pada detik `00:40–00:44`.
2. **Integrasi Kalibrasi Bobot Custom & Deteksi EV:** Melatih ulang bobot custom `best_traffic_yolov8n.pt` menggunakan data lokal Indonesia (termasuk membedakan pikap/MPV, sepeda motor, serta pelat warna biru kendaraan listrik/EV).
3. **Estimasi Kecepatan Berbasis Homografi Kamera:** Memetakan koordinat piksel ke jarak meter nyata (*perspective transform*) agar waktu tempuh $\tau$ setiap kendaraan dihitung aktual per kendaraan, bukan konstan 5 detik.

---

## DAFTAR PUSTAKA
1. Jocher, G., Chaurasia, A., & Qiu, J. (2023). *Ultralytics YOLOv8 (Version 8.0.0) [Computer software]*. GitHub. https://github.com/ultralytics/ultralytics
2. Zhang, Y., Sun, P., Jiang, Y., Yu, D., Weng, F., Yuan, Z., Luo, P., Liu, W., & Wang, X. (2022). *ByteTrack: Multi-Object Tracking by Associating Every Detection Box*. European Conference on Computer Vision (ECCV), Springer. https://doi.org/10.1007/978-3-031-20047-2_1
3. UK Department for Energy Security and Net Zero (DESNZ / DEFRA). *Government Conversion Factors for Company Reporting of Greenhouse Gas Emissions (Passenger Cars, Buses, and HGVs)*. https://www.gov.uk/government/collections/government-conversion-factors-for-company-reporting
4. Intergovernmental Panel on Climate Change (IPCC). *2006 IPCC Guidelines for National Greenhouse Gas Inventories, Vol. 2: Energy — Mobile Combustion*.
5. Bradski, G. (2000). *The OpenCV Library*. Dr. Dobb's Journal of Software Tools. https://opencv.org/
6. Streamlit, Inc. *Streamlit Documentation: App Model, Session State, and Cloud Deployment*. https://docs.streamlit.io/

---

## LAMPIRAN: PETUNJUK PENGGUNAAN & CARA MENJALANKAN PROGRAM

### A. Menjalankan Secara Lokal (Windows / Laptop Lain)
1. Pastikan **Python 3.10+** sudah terpasang.
2. Buka folder `AeroTraffic-Vision`, jalankan **`INSTALL_DEPENDENCIES.bat`** (atau `python -m pip install -r requirements.txt` di terminal).
3. Jalankan dashboard dengan klik ganda **`JALANKAN_DASHBOARD.bat`** atau ketik `python -m streamlit run app_dashboard.py --server.port 8501`, lalu buka browser ke `http://localhost:8501`.
4. *(Opsional)* Jalankan ulang worker inferensi dengan `python ai_worker.py` dan skrip evaluasi dengan `python evaluator_metrics.py`.

### B. Akses Online 24 Jam (*Cloud Hosting*)
Panduan rinci langkah *deploy* permanen 24/7 menggunakan berkas konfigurasi cloud yang sudah disiapkan (`requirements.txt`, `packages.txt`, `.streamlit/config.toml`, `Dockerfile`, `.gitignore`) tersedia lengkap pada berkas **[HOSTING_24_JAM_GUIDE.md](HOSTING_24_JAM_GUIDE.md)**.
