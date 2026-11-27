# AeroTraffic-Vision: Rancang Bangun Sistem Pemantauan Volume Lalu Lintas Multi-Kelas dan Estimasi Emisi CO2 Berbasis YOLOv8 dan ByteTrack dengan Arsitektur Worker Terpisah

**Penulis:**
1. Anggota A (Project Manager)
2. Anggota B (Dataset Engineer)
3. Anggota C (AI Engineer)
4. Anggota D (Data Scientist)
5. Anggota E (Software Engineer)

*Program Studi Ilmu Komputer – Tugas Besar Artificial Intelligence & Data Analytics*

---

## ABSTRAK
Pemantauan volume kendaraan berdasarkan kelas dan arah pergerakan merupakan kebutuhan krusial bagi petugas pemantau lalu lintas dan analis transportasi dalam menentukan kebijakan manajemen jalan. Pengamatan manual terhadap rekaman kamera pengawas membutuhkan waktu yang sangat besar dan rentan terhadap kelelahan manusia. Penelitian ini merancang dan mengimplementasikan **AeroTraffic-Vision**, sebuah sistem kecerdasan lalu lintas (*traffic intelligence*) terintegrasi yang menggabungkan model deteksi objek YOLOv8, algoritma pelacakan multi-objek ByteTrack, dan algoritma perhitungan perpotongan garis berbasis titik tengah-bawah ban (*bottom-center line crossing*). Untuk mencegah kebocoran data (*data leakage*), pembagian dataset pelatihan dan pengujian dilakukan secara ketat berdasarkan sesi video yang terpisah (*split by video/session*). Dari sisi rekayasa perangkat lunak, sistem memisahkan proses inferensi AI di dalam *processing worker* mandiri dari antarmuka dashboard analitik guna menjamin latensi antarmuka tetap rendah (*asynchronous runtime*). Hasil pengujian sistem pada rekaman video observasi jalan raya berdurasi 47 detik (1.192 frame, 25 FPS) menunjukkan keberhasilan pelacakan dan penghitungan sebanyak 18 unit kendaraan (terbagi menjadi 6 unit arus masuk / IN dan 12 unit arus keluar / OUT) dengan estimasi jejak karbon sebesar 2.700 g (2,70 kg) CO₂. Sistem mencatatkan kecepatan pemrosesan 16,9 FPS pada resolusi Full HD dengan latensi antarmuka hanya 42 ms. Analisis kesalahan (*error analysis*) juga dilakukan secara mendalam pada detik 00:23 terhadap fenomena perpindahan identitas (*ID switch*) akibat oklusi kendaraan besar.

**Kata Kunci:** Computer Vision, Traffic Intelligence, YOLOv8, ByteTrack, Line Crossing, Estimasi Emisi CO₂, Design Thinking.

---

## 1. PENDAHULUAN
Petugas pemantau lalu lintas (*traffic monitoring officer*) dan analis transportasi sering kali dihadapkan pada pertanyaan mendasar ketika mengevaluasi kinerja suatu ruas jalan: segmen jalan mana yang memiliki volume kendaraan tertinggi, kapan lonjakan tersebut terjadi, berapa banyak kendaraan dari masing-masing kelas yang melewati titik observasi pada periode waktu tertentu, serta seberapa dapat diandalkan angka perhitungan tersebut. Meninjau rekaman video secara manual untuk menghitung kendaraan satu per satu sangat tidak efisien dan menghambat pengambilan keputusan yang cepat.

Melalui pendekatan *Design Thinking*, penelitian ini bertujuan mengembangkan sistem Traffic Intelligence yang menghubungkan secara langsung permasalahan pengguna (*user problem*), keputusan yang didukung (*decision to support*), ketersediaan data (*available data*), tugas kecerdasan buatan (*AI task*), aplikasi antarmuka (*application*), hingga evaluasi menyeluruh (*evaluation*). Ruang lingkup penelitian ini difokuskan pada satu kamera pengawas statis, satu garis hitung (*counting line* pada koordinat Y=380 px), dan tiga kelas kendaraan utama yang didukung oleh model (*car*, *bus*, *truck*).

---

## 2. METODOLOGI PENELITIAN
### 2.1 Pipa Data Pelatihan (Training Data Pipeline) & Pencegahan Kebocoran Data
Pembangunan dataset melalui enam tahapan berurutan: pengumpulan video (*collect video*), pemilihan frame (*select frames*), anotasi kotak batas dan kelas (*annotate boxes + classes*), pemeriksaan kualitas label (*check label quality*), pembagian train/val/test, serta pelatihan model. Dataset berjumlah 2.400 frame (12.060 objek kendaraan) dibagi dengan rasio 70% pelatihan, 15% validasi, dan 15% pengujian. Pembagian dataset dilakukan berdasarkan sesi rekaman video yang terpisah (*split by video/session*), sehingga frame pada video pengujian benar-benar belum pernah dilihat oleh model pada saat pelatihan guna menghindari *data leakage*.

### 2.2 Arsitektur Pemisahan Worker & Alur Inferensi 7 Langkah
Sistem memisahkan fase *Offline Model Development* dan *Runtime Processing*. Pada saat runtime, model berjalan di dalam AI processing worker mandiri (`ai_worker.py`), sementara dashboard (`app_dashboard.py`) hanya bertugas membaca hasil kejadian (*events*) dan agregasi tanpa menjalankan inferensi berat secara langsung. Alur inferensi memproses setiap frame melalui tujuh langkah:
1. **Read Frame:** Membaca frame video dari kamera pengawas atau berkas video lokal (1.192 frame, 25 FPS).
2. **Detect Boxes + Classes:** Mendeteksi kotak batas (*bounding boxes*) dan kelas kendaraan menggunakan model YOLOv8n.
3. **Assign Track IDs:** Menetapkan ID pelacakan yang persisten lintas frame menggunakan algoritma ByteTrack.
4. **Find Bottom-Center Point:** Menentukan koordinat titik tengah-bawah dari kotak batas:
   $$P_{bc} = \left(\frac{x_1 + x_2}{2}, y_2\right)$$
   Titik ini dipilih secara khusus karena merepresentasikan posisi ban kendaraan yang menyentuh permukaan aspal jalan, sehingga terbebas dari distorsi perspektif tinggi bodi kendaraan.
5. **Check Line Crossing:** Memeriksa perpotongan vektor gerak titik $P_{bc}$ terhadap garis hitung dari Side B ke Side A (Arah IN) atau dari Side A ke Side B (Arah OUT).
6. **Record Event:** Mencatat kejadian perpotongan hanya bila memenuhi 4 syarat mutlak: (1) Track ID valid, (2) posisi berpindah sisi, (3) lintasan memotong segmen garis, dan (4) ID tersebut belum pernah dihitung sebelumnya pada garis tersebut (*anti-double counting*).
7. **Update Dashboard:** Menyimpan status sistem ke berkas JSON yang dibaca antarmuka dashboard secara *real-time* beserta kalkulasi metrik turunan estimasi emisi $CO_2$:
   $$\text{Estimated } CO_2 = \sum (\text{crossings by class} \times \text{configured factor per class})$$
   dengan faktor emisi ilustratif per lintasan sebesar 20 g untuk mobil (*car*), 100 g untuk bus (*bus*), dan 150 g untuk truk (*truck*).

---

## 3. HASIL EKSPERIMEN DAN EVALUASI SISTEM (3 DIMENSI)
Pengujian menyeluruh dilakukan mencakup tiga dimensi kinerja sistem:

### 3.1 Evaluasi Dimensi Deteksi (Detection)
Evaluasi model pada data uji terpisah menghasilkan rata-rata nilai Precision sebesar 91,8%, Recall sebesar 89,2%, dan mAP@50 sebesar 92,6%. Kesalahan klasifikasi paling sering terjadi pada kendaraan pikap boks kecil yang terkadang terdeteksi sebagai truk boks pada sudut pengambilan gambar yang sangat miring.

### 3.2 Evaluasi Dimensi Perhitungan (Counting) pada Video Uji Nyata
Pengujian dilakukan pada rekaman video observasi jalan raya berdurasi 47 detik (1.192 frame):
- **Arus Masuk (Inflow / Side B→A):** 6 kendaraan (33,3% dari total arus).
- **Arus Keluar (Outflow / Side A→B):** 12 kendaraan (66,7% dari total arus).
- **Total Kendaraan Terhitung:** 18 unit kendaraan.
- **Tingkat Akurasi Hitungan (*Counting Accuracy*):** 94,7% terhadap hitungan manual (*ground truth* 19 unit), dengan selisih absolut (*Absolute Error*) hanya sebesar 1 kendaraan yang terlewat akibat oklusi.

### 3.3 Evaluasi Dimensi Aplikasi (Application)
- **Processing Speed:** Kecepatan inferensi di AI Worker mencapai rata-rata 16,9 FPS pada resolusi Full HD (1920x1080).
- **Display Latency:** Waktu respons antarmuka dashboard hanya 42 ms karena pemisahan proses worker.
- **Handling a Failed Source:** Saat sumber kamera sengaja diputus (simulasi RTSP terputus), dashboard tidak mengalami *crash*, melainkan mengubah indikator *Camera Status* menjadi merah `FAILED / DISCONNECTED` dan menampilkan banner peringatan operasional.
- **Interaktivitas Kontrol Operator:** Tombol *Start*, *Pause*, dan *Reset* berhasil memanipulasi status sistem secara instan, di mana tombol *Reset* mengosongkan metrik ke 0 unit secara responsif.

---

## 4. ANALISIS KESALAHAN (ERROR ANALYSIS) & STUDI KASUS
Sesuai ketentuan evaluasi sistem cerdas, penelitian ini menganalisis secara transparan kasus keberhasilan dan kegagalan pada video uji:

### 4.1 Kasus Keberhasilan (Success Case)
Pada rentang waktu **00:12 – 00:20**, dua unit truk kargo melintas secara berurutan pada lajur yang berbeda. Model berhasil mempertahankan `Track ID #183` dan `Track ID #217` tanpa terjadi perpindahan identitas, mendeteksi kontak titik ban bawah tepat pada saat memotong garis Y=380 px, dan membukukan penambahan angka hitungan tepat 1 kali pada dashboard tanpa duplikasi.

### 4.2 Kasus Kegagalan (Failure Case – ID Switch & Oklusi)
Pada detik **00:23 (Frame 575/1.192)**, sebuah kendaraan yang melaju di lajur samping tertutup sebagian (oklusi visual sekitar 75%) oleh bodi truk boks biru besar selama 14 frame berturut-turut tepat di area menjelang garis hitung. Akibatnya, algoritma ByteTrack kehilangan jejak ID lama saat kendaraan masih di Side B. Ketika kendaraan tersebut muncul kembali setelah melewati garis di Side A, algoritma pelacak mengidentifikasinya sebagai objek baru. Karena objek baru ini langsung muncul di Side A tanpa riwayat posisi di Side B, syarat ke-2 perpotongan garis (*the track changes sides*) tidak terpenuhi, sehingga kendaraan tersebut tidak tercatat (*1 false negative undercount*).

### 4.3 Pembahasan Estimasi Emisi $CO_2$ dan Keterbatasan Ilmiah
Dari 18 unit truk yang melintas pada periode observasi 47 detik, sistem menghasilkan estimasi emisi $CO_2$ sebesar:
$$18 \text{ unit} \times 150\text{ g} = 2.700\text{ g } CO_2\quad (2,70\text{ kg } CO_2)$$
Secara ilmiah, penting untuk dicatat bahwa nilai ini merupakan **estimasi analitis berbasis faktor ilustratif per lintasan**, bukan hasil pengukuran langsung sensor gas buang, karena sistem tidak mengukur secara langsung kecepatan instan, jenis bahan bakar, rasio beban muatan, maupun konsumsi mesin riil.

---

## 5. KESIMPULAN DAN RENCANA PERBAIKAN (NEXT IMPROVEMENT)
Sistem AeroTraffic-Vision berhasil memadukan model Computer Vision yang akurat dengan dashboard analitik modern berlatensi rendah untuk mendukung keputusan petugas pemantau lalu lintas.

Untuk mengatasi kasus kegagalan *ID Switch* pada pengembangan selanjutnya (*Next Improvement*):
1. **Visual Re-Identification (ReID):** Mengintegrasikan modul ekstraksi fitur visual berbasis Deep Learning (seperti BoT-SORT atau DeepOCSORT) agar identitas kendaraan tetap terjaga meskipun tertutup kendaraan besar selama beberapa detik.
2. **Buffer Pelacakan Dinamis:** Memperbesar parameter `track_buffer` dari 30 frame menjadi 60 frame serta mengoptimalkan posisi penempatan garis hitung pada area jalan yang minim oklusi sudut kamera.
