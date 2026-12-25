# Songletter 💌

**Klasifikasi Emosi Multilabel pada Teks Menggunakan BiLSTM dan GRU untuk Rekomendasi Musik Berbasis Web**

UAP Machine Learning · Modul 6 · Kelas 7A · [@aufa22](https://github.com/aufa22)

[Instalasi](#instalasi) · [Dataset](#dataset) · [Arsitektur](#arsitektur) · [Hasil evaluasi](#hasil-evaluasi) · [Analisis kesalahan](results/analisis/README.md) · [Lima grafik dalam PDF](results/analisis/Songletter.pdf)

**[Buka live demo Songletter](https://songletter.streamlit.app/)** · Streamlit Community Cloud · Bisa dicoba tanpa login.

Untuk demo, tekan **Tulis surat**, lalu ketik “Aku senang lulus tapi sedih harus berpisah” lalu tekan **Kirim surat**. Gunakan contoh tanpa informasi pribadi. Pemuatan pertama bisa lebih lama saat server menyiapkan model.

**Misty Morning** menyambut pengguna dengan jendela persegi panjang, rak buku, dan lampu gantung. Cahaya pagi bergerak dari danau berkabut hingga ke rak dan meja. **Midnight Drizzle** tampil saat Sedih dominan. Setelah surat dikirim, [pemilih tema](src/themes.py) membandingkan emosi yang ditampilkan oleh setidaknya satu model. Untuk setiap kandidat, aplikasi menghitung rata-rata skor mentah dari kedua model sebelum pembulatan. Skor rata-rata tertinggi menentukan tampilan. Jika hanya satu model tersedia, aplikasi memakai skornya. Jika seri, urutan prioritasnya Sedih, Cinta, Senang, Marah, Takut, lalu Netral. Pemilihan ini hanya mengubah tampilan. Prediksi dan rekomendasi lagu kedua model tetap terpisah.

| Tema | Animasi | Contoh uji lokal dengan ambang otomatis |
|---|---|---|
| Cinta · Sakura Blush | Sakura bergoyang dan kelopak berjatuhan | Aku salting banget digombalin hari ini |
| Senang · Sunny Meadow | Bunga matahari tertiup angin dan kupu-kupu | Aku bahagia banget hari ini |
| Sedih · Midnight Drizzle | Hujan di jendela | Aku sedih banget hari ini |
| Marah · Autumn Ember | Daun maple tertiup angin | Aku marah banget sama dia |
| Takut · Lavender Haven | Wisteria bergoyang dan kunang-kunang | Aku takut sekali |
| Netral · Forest Whisper | Daun melayang dan riak air | Aku sedang membaca buku |

Setelah prediksi selesai, suasana kamar berganti bertahap selama 1,8 detik. Posisi jendela, rak buku, dan tanaman merambat tetap selaras. Tema terakhir bertahan saat pengguna mengetik surat berikutnya. Uap minuman dan kucing tidur hadir di semua tema. Animasi mengikuti pengaturan pengurangan gerakan di perangkat. Huruf Jersey 10 dan VT323 beserta lisensinya tersedia di [assets](assets/).

![Ilustrasi transisi dari Misty Morning ke Cinta dan Sedih](results/web/misty-morning.gif)

## Latar belakang dan tujuan

“Aku senang akhirnya lulus, tapi sedih harus berpisah.” Satu pilihan mood sulit mewakili kedua perasaan dalam kalimat ini. Songletter meminta pengguna menulis surat singkat, lalu menampilkan emosi yang dikenali oleh dua model beserta rekomendasi lagu untuk masing-masing hasil.

Proyek ini menguji kemampuan BiLSTM dan GRU mengenali beberapa emosi sekaligus. Kedua arsitektur memakai data, mekanisme attention, dan prosedur evaluasi yang sama. Rekomendasi musik memakai pemetaan mood yang dirancang terpisah sehingga hubungan antara prediksi teks dan pilihan lagu dapat ditelusuri.

## Cara menggunakan Songletter

1. Buka menu **☰** di kanan atas. Pilih **Evaluasi model** untuk membandingkan hasil uji atau pilih bahasa sesuai teks yang akan ditulis, Indonesia atau Inggris.
   Dalam mode English, jika langdetect mengenali teks Indonesia dengan skor minimal 0,90, aplikasi menerjemahkannya sebelum prediksi. Untuk curhatan Indonesia yang singkat atau bercampur bahasa, pilih Indonesia karena deteksi otomatis bisa keliru.
2. Tekan **Tulis surat** atau **Write a letter** untuk membuka amplop. Tulis curhatan hingga 800 karakter. Gunakan kalimat singkat karena model membaca 32 token pertama setelah praproses bahasa Inggris.
3. Biarkan **Ambang otomatis** aktif untuk memakai ambang hasil validasi. Pilihan manual menerapkan satu ambang ke semua emosi.
4. Tekan **Kirim surat**. Bandingkan label dan skor BiLSTM dengan GRU. Tekan **Lihat rekomendasi** atau gulir ke bawah. Buka **Skor lainnya** atau **Lihat hasil terjemahan** untuk menelusuri prediksi.
5. Pilih judul lagu untuk membuka halaman track di Spotify. Untuk memulai lagi dengan kertas kosong, tekan **Tulis surat baru** atau **Write new letter**. Daftar lagu bisa berubah saat surat yang sama dikirim ulang.

<details>
<summary>Arsip desain sebelumnya di HP dan tablet</summary>

<img src="results/web/songletter-390.png" width="30%" alt="Satu kolom hasil di layar HP">
<img src="results/web/songletter-768.png" width="60%" alt="Dua kolom hasil di layar tablet">

[Lihat hasil pengujian tampilan dan fungsi](results/web/README.md)

</details>

## Instalasi

Gunakan **Python 3.12**, Git, dan koneksi internet untuk instalasi. Pengujian dilakukan pada Windows dengan Python 3.12.14. [Model final](models/README.md) sudah disertakan sehingga aplikasi dapat dicoba tanpa pelatihan ulang.

```bash
git clone https://github.com/aufa22/songletter.git
cd songletter
```

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### Linux dan macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Buka alamat lokal yang dicetak Streamlit, biasanya [localhost:8501](http://localhost:8501). Jalankan perintah dari direktori utama proyek. Tekan Ctrl+C di terminal untuk menghentikan server.

Saat pertama kali menerima teks Indonesia, server mengunduh [model OPUS-MT dalam format CTranslate2](https://huggingface.co/Sams200/opus-mt-id-en). Jika unduhan gagal, periksa akses ke Hugging Face atau coba surat berbahasa Inggris dengan mode English. Terjemahan berjalan di server aplikasi. Permintaan sampul ke Spotify hanya menggunakan URL lagu.

## Dataset

### GoEmotions

Songletter memakai pembagian resmi [GoEmotions dari Google Research](https://github.com/google-research/google-research/tree/master/goemotions/data), yang juga tersedia melalui [Hugging Face, konfigurasi simplified](https://huggingface.co/datasets/google-research-datasets/go_emotions). Dataset berisi komentar Reddit dalam bahasa Inggris. [Pemuat data](src/data_loader.py) mengunduh TSV asli saat pelatihan atau evaluasi pertama.

| Bagian | Teks asli | Tujuan |
|---|---:|---|
| Latih | 43.410 | Mempelajari kosakata dan bobot model |
| Validasi | 5.426 | Memilih epoch dan ambang setiap emosi |
| Uji | 5.427 | Membandingkan hasil prediksi |
| **Total** | **54.263** | **5.397 teks memiliki beberapa label setelah pemetaan** |

[Augmentasi](src/augment.py) menambahkan 3.281 teks sintetis ke data latih, termasuk 1.445 contoh multilabel. Rasio tambahan sekitar 7,56% dari data latih asli. Total akhir **46.691 teks latih**. Validasi dan pengujian hanya menggunakan data asli.

![Jumlah teks per label, seluruh pembagian asli](results/analisis/distribusi.png)

Satu komentar dapat masuk beberapa batang. Senang muncul pada 19.793 teks dan Takut pada 929 teks. Pembobotan kelas memperbesar kontribusi kesalahan pada contoh positif yang jarang muncul.

### Delapan label pelatihan dan enam emosi web

Dari 27 kategori emosi dan Netral, pemetaan Ekman menghasilkan enam kelompok emosi. Songletter mempertahankan Netral dan memisahkan Cinta dari Senang. Kedua model menghasilkan delapan skor. Web menyaring Jijik dan Terkejut **sebelum** menerapkan ambang. Jika tak ada skor yang lolos, web memilih skor tertinggi dari enam emosi aktif.

| Emosi web | Label model | Mood musik |
|---|---|---|
| Senang | joy | Happy, Energetic |
| Sedih | sadness | Sad, Calm |
| Cinta | love | Romantic |
| Marah | anger | Energetic, Calm |
| Takut | fear | Calm |
| Netral | neutral | Calm, Happy |

### Katalog musik

[Katalog utama](data/README.md) berisi 686 lagu dari [Musicblogger](https://www.kaggle.com/datasets/musicblogger/spotify-music-data-to-identify-the-moods) dengan tambahan tautan Spotify. **Status lisensi sumber tercatat Unknown. Izin redistribusi publik belum terkonfirmasi.** Kurasi tambahan tersedia di [playlists.csv](config/playlists.csv), [catalog.csv](config/catalog.csv) dan [romance.csv](config/romance.csv). Setelah penggabungan, terdapat 883 ID unik. Tanpa CSV utama, tersedia 205 ID kurasi. Variabel lingkungan `SONGLETTER_CATALOG` dapat menunjuk CSV pengganti.

[Rekomendasi](src/recommender.py) mengutamakan playlist pribadi pada empat dari lima posisi per model. Posisi terakhir mengutamakan katalog lain. Jika kandidat terbatas, sumber lain mengisi tempat yang tersisa. Pemilihan diacak dengan artis berbeda per daftar dan ID lagu berbeda antarmodel. [Sampul](src/covers.py) dimuat melalui [Spotify oEmbed](https://developer.spotify.com/documentation/embeds/reference/oembed) dengan ilustrasi lokal sebagai cadangan. Model emosi hanya dilatih pada teks.

## Arsitektur

```mermaid
flowchart TD
  A[Surat pengguna] --> B{Bahasa}
  B -->|Indonesia| C[Normalisasi slang dan terjemahan]
  B -->|Inggris| D[Pembersihan dan tokenisasi]
  C --> D
  D --> E[Padding atau pemotongan hingga 32 token]
  E --> F[Embedding dan BiLSTM]
  E --> G[Embedding dan GRU]
  F --> H[Attention 4 kepala dan sigmoid]
  G --> I[Attention 4 kepala dan sigmoid]
  H --> J[Seleksi emosi BiLSTM]
  I --> K[Seleksi emosi GRU]
  J --> L[Rekomendasi BiLSTM]
  K --> M[Rekomendasi GRU]
```

[Normalisasi](src/translation.py) mengubah beberapa istilah sehari-hari, misalnya *salting* menjadi *tersipu*. [Praproses](src/preprocessing.py) mengubah huruf menjadi kecil, membersihkan URL dan spasi, lalu menggunakan tokenizer masing-masing model. Kata di luar kosakata dipetakan ke token OOV.

| Konfigurasi | BiLSTM Attention | GRU Attention |
|---|---|---|
| Arah pembacaan | Maju dan mundur | Maju |
| Unit recurrent | 32 per arah | 64 |
| Parameter | 1.004.008 | 1.004.136 |
| Kosakata maksimum dan dimensi embedding | 15.000 × 64 | 15.000 × 64 |
| Attention | 4 kepala aditif | 4 kepala aditif |
| Lapisan klasifikasi | Dense 64, ReLU | Dense 64, ReLU |
| Keluaran | 8 sigmoid | 8 sigmoid |

Setiap kepala attention mempelajari bobot untuk posisi kata. Posisi padding diabaikan. Empat ringkasan berbobot digabungkan sebelum klasifikasi. Sigmoid memberi skor independen per label sehingga persentase tidak harus berjumlah 100%. Detail tersedia di [model.py](src/model.py).

### Pelatihan dan pemilihan ambang

[Pelatihan](src/train.py) menggunakan Adam, weighted binary cross-entropy, batch 256, seed 42, dropout 0,35 dan 0,25, serta batas delapan epoch. Bobot positif tiap label adalah akar rasio frekuensi label terbanyak terhadap frekuensi label tersebut, dibatasi hingga 6. [Pencarian ambang](src/thresholds.py) mengoptimalkan Macro-F1 pada validasi dengan mencoba nilai 0,05 hingga 0,90 per label.

![Kurva loss pelatihan dan validasi](results/analisis/loss.png)

Kedua model mencapai loss validasi terendah pada epoch 3. Loss latih terus turun saat loss validasi naik pada epoch 4 dan 5. Pola ini mengindikasikan overfitting. Early stopping menghentikan pelatihan setelah dua epoch tanpa perbaikan dan memulihkan bobot epoch 3.

## Hasil evaluasi

**Cakupan angka di bawah adalah delapan label pada 5.427 teks uji bahasa Inggris.** Evaluasi ini tidak mengukur kualitas terjemahan, tampilan enam emosi, atau kepuasan pendengar terhadap rekomendasi.

| Metrik | BiLSTM | GRU |
|---|---:|---:|
| Micro-F1 | 61,89% | **63,49%** |
| Macro-F1 | 58,22% | **59,27%** |
| Presisi mikro | 56,71% | **57,78%** |
| Recall mikro | 68,11% | **70,46%** |
| Exact match | 45,68% | **45,79%** |
| Hamming loss ↓ | 11,50% | **11,11%** |
| Seluruh label tepat pada 513 contoh multilabel | 99 | **107** |

**GRU unggul 1,60 poin persentase pada Micro-F1**, tetapi hanya enam teks lebih banyak yang seluruh labelnya tepat. Micro-F1 menggabungkan keputusan lintas label. Macro-F1 memberi bobot sama untuk tiap emosi. Exact match menuntut kecocokan seluruh label, sedangkan Hamming loss menghitung proporsi keputusan label yang salah.

![F1 per emosi](results/analisis/f1.png)

### Analisis kesalahan

- **Senang** — GRU menemukan 1.510 dari 1.923 kasus, dibandingkan 1.360 oleh BiLSTM. Jumlah prediksi Senang yang berlebih ikut naik dari 419 menjadi 618.
- **Netral** — BiLSTM menambahkan Netral secara keliru pada 1.389 teks dan GRU pada 1.465 teks. Pola ini dapat mengubah pilihan mood musik.
- **Emosi campuran** — Saat targetnya Cinta dan Sedih, prediksi Cinta saja kehilangan satu label dan gagal pada exact match. Pengguna bisa menerima daftar yang terlalu romantis.
- **Negasi** — Pada contoh “aku nggak sedih kok malah bahagia banget”, BiLSTM memilih Sedih dan GRU memilih Senang serta Sedih. Hasil dapat dipengaruhi terjemahan maupun model klasifikasi.

<details>
<summary>Confusion matrix kedua model</summary>

Baris menunjukkan kondisi aktual, kolom menunjukkan prediksi. Setiap matriks mewakili satu keputusan biner pada 5.427 teks.

![Matriks BiLSTM](results/analisis/matrix_bilstm.png)
![Matriks GRU](results/analisis/matrix_gru.png)

</details>

[Analisis terperinci](results/analisis/README.md) · [Prediksi per ID](results/analisis/predictions.csv) · [Hasil BiLSTM](results/bilstm.json) · [Hasil GRU](results/gru.json)

### Eksperimen tambahan dan batasan

Pada [40 curhatan Indonesia](results/context.json), Micro-F1 Attention mencapai 79,28% untuk BiLSTM dan 83,48% untuk GRU. Kumpulan diagnostik ini kecil, berlabel manual, dan dipakai berulang. Angkanya belum mewakili pengguna umum.

[Eksperimen kontras](results/contrast/README.md) menambahkan 929 pasangan kalimat dan penalti untuk perbedaan skor. BiLSTM membaik dari 4 menjadi 7 pasangan tepat pada 9 pasangan tambahan yang disaring. Namun Micro-F1 resmi turun menjadi 61,60% untuk BiLSTM dan 61,96% untuk GRU. Kedua versi Attention awal dipertahankan agar perbandingan memakai prosedur yang sama dengan hasil agregat lebih tinggi. Eksperimen menggunakan satu seed dan mengubah data serta fungsi loss bersamaan.

## Reproduksi dan pengujian

Perintah berikut memakai Python dari lingkungan virtual aktif. Di PowerShell, ganti `python` dengan `.\.venv\Scripts\python.exe` bila lingkungan belum diaktifkan.

```bash
python -m unittest test_web test_catalog test_contrast
python -m src.attention_audit
python -m src.attention_plots
```

Audit menghitung ulang prediksi dari checkpoint final dan mencocokkan metrik dengan laporan tersimpan. Uji web memakai penerjemah Indonesia, sehingga membutuhkan koneksi internet jika model penerjemah belum tersimpan.

<details>
<summary>Pelatihan ulang dan eksperimen opsional</summary>

Gunakan salinan kerja terpisah karena pelatihan standar menimpa model dan evaluasi menulis ulang laporan.

```bash
python -m src.train --model both --epochs 8
python -m src.evaluate
python -m src.compare
python -m src.attention_audit
python -m src.attention_plots
```

Eksperimen berikut memakai subfolder `contrast/` dan memerlukan checkpoint Attention pembanding.

```bash
python -m src.train --contrast
python -m src.contrast_eval
python -m src.contrast_report
```

</details>

## Struktur repository

| Lokasi | Isi |
|---|---|
| [app.py](app.py) | Navigasi dan pengaturan bahasa |
| [app_pages/room.py](app_pages/room.py) | Eksekusi dua model dan rekomendasi lagu |
| [app_pages/evaluation.py](app_pages/evaluation.py) | Evaluasi model pada data uji |
| [src/](src/) | Praproses, pelatihan, evaluasi, penerjemahan dan rekomendasi |
| [models/](models/) | Dua checkpoint final, tokenizer, metadata dan riwayat loss |
| [data/](data/) dan [config/](config/) | Katalog, konfigurasi label dan kalimat diagnostik |
| [assets/](assets/) | Gambar, CSS, font dan lisensi font |
| [results/](results/) | Laporan, grafik evaluasi, eksperimen dan tangkapan layar |
| [requirements.txt](requirements.txt) | Dependensi Python |

## Referensi

- [Demszky dkk. (2020), GoEmotions: A Dataset of Fine-Grained Emotions](https://aclanthology.org/2020.acl-main.372/)
- [OPUS-MT Indonesia–Inggris](https://huggingface.co/Helsinki-NLP/opus-mt-id-en)
- [Panduan atribusi Spotify](https://developer.spotify.com/documentation/design)
- [Acuan struktur dokumentasi UAP oleh Haidar Dimas Heryanto](https://github.com/Dimashery/Modul_6_ML-UAP_Haidar-Dimas-Heryanto)
