# Songletter

Klasifikasi Emosi Multilabel pada Teks Menggunakan BiLSTM dan GRU untuk Rekomendasi Musik Berbasis Web

Proyek ini membangun sistem yang:
1. menerima teks berbahasa Indonesia atau Inggris dari pengguna,
2. memprediksi beberapa emosi sekaligus (*multi-label classification*) menggunakan model BiLSTM dan GRU,
3. mengubah hasil prediksi emosi menjadi rekomendasi musik,
4. menampilkan hasilnya melalui aplikasi web berbasis Streamlit.

## Dataset

Menggunakan **GoEmotions** dari Google Research:
https://huggingface.co/datasets/google-research-datasets/go_emotions

GoEmotions berisi komentar Reddit berbahasa Inggris dengan anotasi 27 kategori emosi dan satu kategori `neutral`. Skrip mengunduh [TSV resmi Google Research](https://github.com/google-research/google-research/tree/master/goemotions/data) dan memetakan label ke enam kelompok Ekman ditambah neutral. Setiap teks dapat memuat beberapa kelompok.

Mode Indonesia menerjemahkan teks di server Songletter sebelum meneruskannya ke model emosi berbahasa Inggris. Saat pertama kali dipakai, aplikasi mengunduh [konversi CTranslate2](https://huggingface.co/Sams200/opus-mt-id-en) dari model [OPUS-MT Indonesia–Inggris oleh Helsinki-NLP](https://huggingface.co/Helsinki-NLP/opus-mt-id-en). Curhatan diproses di server Songletter dan tidak dikirim ke layanan penerjemahan eksternal. Skor pengujian GoEmotions mengukur model pada teks bahasa Inggris asli.

## Struktur repository

```text
songletter/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── config/
│   └── labels.json
├── data/
│   └── README.md
├── models/
│   └── README.md
├── notebooks/
│   └── README.md
└── src/
    ├── __init__.py
    ├── data_loader.py
    ├── preprocessing.py
    ├── model.py
    ├── train.py
    ├── evaluate.py
    └── recommender.py
```

## Instalasi

Eksperimen ini menggunakan Python 3.12.14.

```bash
git clone https://github.com/aufa22/songletter.git
cd songletter

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

## Alur menjalankan proyek

### 1. Latih model

```bash
python -m src.train --model bilstm --epochs 8
```

Untuk GRU:

```bash
python -m src.train --model gru --epochs 8
```

Model terbaik disimpan di folder `models/` beserta tokenizer dan metadata label.

### 2. Evaluasi model

```bash
python -m src.evaluate --model bilstm
python -m src.evaluate --model gru
python -m src.compare
```

Evaluasi mencakup micro-F1, macro-F1, precision, recall, dan subset accuracy.

### 3. Jalankan aplikasi web

```bash
streamlit run app.py
```

Aplikasi membutuhkan salah satu checkpoint hasil pelatihan. Jika checkpoint belum tersedia, aplikasi akan menampilkan petunjuk untuk melatih model terlebih dahulu.

## Rancangan metode

- **Masukan:** teks bebas.
- **Representasi:** tokenisasi dan padding sequence.
- **Model:** embedding → BiLSTM atau GRU → pooling → dense → sigmoid.
- **Keluaran:** probabilitas untuk setiap label emosi.
- **Keputusan multilabel:** label dipilih jika probabilitas melewati ambang 0,30 atau sama dengannya. Jika semua di bawah ambang, aplikasi dan evaluasi memilih satu skor tertinggi.
- **Rekomendasi musik:** pemilihan acak hingga lima artis berbeda berdasarkan emosi dan mood lagu.

Karena satu teks dapat memiliki beberapa emosi, lapisan keluaran menggunakan `sigmoid` (bukan `softmax`) dan fungsi loss `binary_crossentropy`.

## Pengembangan lanjutan

- Lakukan tuning threshold berdasarkan validation set.
- Uji stabilitas hasil dengan beberapa seed.
- Tambahkan confusion analysis per label dan kurva precision-recall.
- Ganti katalog musik contoh dengan API katalog musik yang sah/berizin.
- Untuk rekomendasi personal, tambahkan preferensi genre, bahasa, dan tempo.

## Batasan

Songletter membaca `data/data_moods_spotify.csv` atau file bernama sama di folder induk proyek. Katalog lokal berasal dari [Musicblogger di Kaggle](https://www.kaggle.com/datasets/musicblogger/spotify-music-data-to-identify-the-moods), dengan tambahan kolom `Link Spotify`. Lisensi tercatat Unknown. CSV tidak disertakan dalam Git. Pemetaan emosi ke mood merupakan aturan aplikasi. Prediksi emosi bukan diagnosis psikologis.
## Hasil eksperimen awal

Sebanyak 54.263 komentar dibagi mengikuti data resmi Google Research menjadi 43.410 teks latih, 5.426 validasi dan 5.427 uji. Tokenizer hanya belajar dari teks latih. Setiap komentar diubah menjadi maksimal 32 token dan setiap token diwakili vektor 64 dimensi. Posisi padding diabaikan saat pemrosesan urutan dan perataan fitur.

BiLSTM membaca urutan maju dan mundur dengan 32 unit per arah. GRU membaca urutan maju dengan 64 unit. Keduanya belajar memperkecil kesalahan pada tujuh label menggunakan Adam, batch 256 dan seed 42. Loss validasi terendah terjadi pada epoch ke-4. Pelatihan berhenti setelah dua epoch berikutnya tanpa perbaikan dan bobot terbaik dipulihkan.

| Metrik uji pada ambang 0,30 | BiLSTM | GRU |
|---|---:|---:|
| Micro-F1 | 58,25% | 59,92% |
| Macro-F1 | 33,01% | 37,12% |
| Precision micro | 56,37% | 55,67% |
| Recall micro | 60,25% | 64,88% |
| Semua label tepat | 49,20% | 45,64% |
| Semua label tepat khusus teks berlabel jamak | 35/459 | 70/459 |
| Waktu latih lokal | 33,41 dtk | 31,25 dtk |

![F1 per emosi dan loss validasi](results/perbandingan.png)

Micro-F1 menggabungkan keputusan dari seluruh label. Macro-F1 memberi bobot sama pada setiap kategori. Skor tepat penuh mensyaratkan semua label benar tanpa tambahan. BiLSTM lebih sering tepat penuh secara keseluruhan, sedangkan GRU mengenali lebih banyak label benar dan lebih sering tepat pada teks dengan emosi campuran. Contoh uji manual di Streamlit untuk “I'm so happy and so sad at the same time.” menghasilkan sadness pada BiLSTM dan sadness serta joy pada GRU.

Dari 5.427 teks uji, 42 juga muncul pada data latih setelah penyeragaman huruf dan penghapusan spasi tepi. Pada 5.385 teks sisanya, micro-F1 BiLSTM sebesar 58,06% dan GRU 59,75%.

Hasil ini berasal dari satu kali percobaan per arsitektur pada konfigurasi akhir. F1 GRU untuk fear dan disgust masih nol. Data uji memuat 98 contoh fear dan 123 disgust, jauh lebih sedikit dibandingkan 2.104 joy. Prioritas berikutnya adalah menentukan ambang tiap emosi menggunakan data validasi. Evaluasi ini mengukur prediksi emosi, belum mengukur kecocokan lagu.
