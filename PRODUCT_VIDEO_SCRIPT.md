# NASKAH LENGKAP PRODUCT VIDEO & PANDUAN PRESENTASI PITCHING (REVISI FINAL)
**Proyek:** AeroTraffic-Vision (Traffic Intelligence & CO₂ Analytics)  
**Program Studi:** Teknik Elektro – Tugas Besar Artificial Intelligence & Data Analytics  
**Durasi Total:** 5 Menit (Masing-masing anggota berbicara ~1 menit secara bergantian)

---

### SEGMEN 1 (00:00 – 01:00): Masalah Pengguna, Ruang Lingkup & Design Thinking
* **Pembicara:** **Heru Nurwaskitho Aji (Project Manager)**
* **Visual Layar:** 
  1. Cuplikan rekaman CCTV lalu lintas observasi.
  2. Diagram alur sistem: *User Problem → Decision to Support → Available Data → AI Task → Application → Evaluation*.
* **Naskah Dialog:**
  > "Halo semuanya, perkenalkan kami dari tim pengembang **AeroTraffic-Vision**. Proyek ini berakar dari masalah nyata yang dihadapi petugas pemantau lalu lintas dan analis transportasi: bagaimana menghitung volume kendaraan berdasarkan kelas dan arah pergerakan secara akurat tanpa harus menonton rekaman video secara manual berjam-jam? 
  > 
  > Keputusan yang ingin kami dukung adalah efisiensi analisis kapasitas jalan dan penentuan waktu puncak kepadatan. Menerapkan pendekatan *Design Thinking*, kami menetapkan ruang lingkup sistem secara terukur pada satu kamera observasi statis, satu garis hitung di Y=380 piksel, dan tiga kelas kendaraan utama: mobil, bus, dan truk. Sistem ini kami rancang utuh dari hulu ke hilir untuk menghasilkan keputusan transportasi yang terukur dan reliabel."

---

### SEGMEN 2 (01:00 – 02:00): Pipa Data & Aturan Split Anti-Data Leakage
* **Pembicara:** **Fulvian Faros Perdana (Dataset Engineer)**
* **Visual Layar:**
  1. Bagan Gambar 1: Pipeline dataset 6 tahap.
  2. Cuplikan berkas `dataset_pipeline.py` dan distribusi pembagian dataset (70% Train, 15% Val, 15% Unseen Test).
* **Naskah Dialog:**
  > "Untuk memastikan model AI memiliki kemampuan generalisasi yang sesungguhnya di lapangan, saya mengelola pipa data pelatihan melalui enam tahap: pengumpulan video, pemilihan frame tiap interval 15 frame, anotasi kotak batas dan kelas kendaraan, audit kualitas label, hingga pembagian dataset. 
  > 
  > Dari total 2.400 frame dan 12.060 objek kendaraan, prinsip paling krusial yang kami terapkan adalah **Split Rule per Sesi Video**. Kami membagi data latih, validasi, dan data uji berdasarkan sesi rekaman video yang terpisah, bukan diacak per frame. Dengan cara ini, data uji kami benar-benar bersifat *unseen*, sehingga hasil evaluasi bebas dari bias kebocoran data (*data leakage*)."

---

### SEGMEN 3 (02:00 – 03:00): Arsitektur AI Worker & Logika Titik Roda Bawah
* **Pembicara:** **Nouvaly Zahran (AI Engineer)**
* **Visual Layar:**
  1. Animasi/Bagan Gambar 3 & 4: Konsep titik *bottom-center* menyentuh garis hitung.
  2. Cuplikan kode `ai_worker.py` (YOLOv8n + ByteTrack).
* **Naskah Dialog:**
  > "Pada sisi kecerdasan buatan, sistem menjalankan alur inferensi tujuh langkah di dalam AI Worker mandiri. Kami menggabungkan model deteksi YOLOv8n dengan algoritma pelacak ByteTrack untuk mempertahankan ID kendaraan yang persisten lintas frame.
  > 
  > Kunci akurasi perhitungan kami terletak pada penentuan **titik tengah-bawah (bottom-center point)** dari kotak kendaraan. Titik ini merepresentasikan posisi kontak ban secara fisik dengan permukaan aspal, sehingga terbebas dari distorsi perspektif tinggi bodi truk. Sistem hanya akan menambah hitungan jika memenuhi **empat syarat mutlak**: Track ID valid, posisi berpindah sisi garis, lintasannya memotong garis secara geometris, dan ID tersebut belum pernah dihitung sebelumnya pada garis tersebut."

---

### SEGMEN 4 (03:00 – 04:00): Demonstrasi Aplikasi Dashboard & Uji Ketahanan
* **Pembicara:** **Noval Bani Putra (Software Engineer)**
* **Visual Layar:**
  1. Rekaman layar (*screen recording*) dashboard modern *AeroTraffic-Vision Command Center* (`app_dashboard.py`).
  2. Demonstrasi pemutaran video beranotasi, respon tombol Start/Pause/Reset, dan simulasi kamera gagal (*FAILED*).
* **Naskah Dialog:**
  > "Berikut adalah demonstrasi langsung aplikasi dashboard AeroTraffic-Vision yang telah kami bangun dengan tema modern *Command Center*. Sesuai arsitektur sistem, inferensi AI berjalan di worker latar belakang, sedangkan dashboard ini hanya membaca state agregasi secara asinkron sehingga latensi antarmuka sangat responsif, hanya 42 milidetik pada kecepatan 16,9 FPS Full HD.
  > 
  > Dashboard ini dilengkapi empat panel utama: **Panel Video** yang menampilkan visualisasi kotak deteksi dan garis hitung; **Panel Summary** dengan metrik arus dan grafik distribusi; **Panel Controls** yang menyediakan kendali Start, Pause, Reset, dan penggeser garis; serta **Panel Quality**. Ketika sumber kamera sengaja diputus pada pengujian, sistem kami terbukti tangguh dengan otomatis menampilkan peringatan merah *FAILED/DISCONNECTED* tanpa membuat aplikasi mengalami crash."

---

### SEGMEN 5 (04:00 – 05:00): Evaluasi 3 Dimensi, Analisis Error & Rencana Perbaikan
* **Pembicara:** **Andrew Setiawan (Data Scientist)**
* **Visual Layar:**
  1. Tabel metrik evaluasi offline (mAP@50 92,6%).
  2. Hasil counting video demonstrasi 47 detik: 18 unit (6 IN, 12 OUT) & estimasi emisi 2,70 kg CO₂.
  3. Cuplikan perbandingan Kasus Sukses (00:12–00:20) vs Kasus Kegagalan Oklusi pada detik 00:23.
* **Naskah Dialog:**
  > "Dari sisi evaluasi, model kami mencatatkan mAP@50 sebesar 92,6% pada unseen test set. Pada video demonstrasi 47 detik dengan 1.192 frame, sistem berhasil menghitung 18 perpotongan truk yang terbagi menjadi 6 arah masuk dan 12 arah keluar, dengan akurasi 94,7% terhadap 19 kendaraan manual. Dari data tersebut, estimasi emisi CO₂ tercatat sebesar 2.700 gram atau 2,70 kilogram berdasarkan faktor konfigurasi 150 gram per truk.
  > 
  > Sebagai transparansi ilmiah, kami menampilkan kasus sukses pada detik 00:12 saat dua truk berurutan terhitung sempurna, serta satu kasus kegagalan pada **detik 00:23** ketika sebuah kendaraan di lajur samping tertutup oleh truk boks besar sehingga memicu ID Switch dan menyebabkan undercount 1 unit. Untuk pengembangan ke depan, kami akan mengintegrasikan modul *Visual Re-Identification (ReID)* agar pelacakan tetap konsisten di tengah oklusi kendaraan besar. Terima kasih!"
