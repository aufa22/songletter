# Klasifikasi Emosi Multilabel pada Teks Menggunakan BiLSTM dan GRU untuk Rekomendasi Musik Berbasis Web

Proyek ini membangun sistem yang:
1. menerima teks berbahasa Inggris dari pengguna,
2. memprediksi beberapa emosi sekaligus (*multi-label classification*) menggunakan model BiLSTM dan GRU,
3. mengubah hasil prediksi emosi menjadi rekomendasi musik,
4. menampilkan hasilnya melalui aplikasi web berbasis Streamlit.

## Dataset

Menggunakan **GoEmotions** dari Google Research:
https://huggingface.co/datasets/google-research-datasets/go_emotions

GoEmotions berisi komentar Reddit berbahasa Inggris dengan anotasi 27 kategori emosi dan satu kategori `neutral`. Dataset tidak disertakan di repository ZIP ini. Dataset akan diunduh melalui Hugging Face Datasets saat menjalankan proses persiapan data.

> Catatan: GoEmotions berbahasa Inggris. Model dan demo awal ini ditujukan untuk input bahasa Inggris. Input bahasa Indonesia perlu diterjemahkan atau didukung dengan dataset/model multilingual sebelum digunakan sebagai sistem produksi.

## Struktur repository

```text
emotion-music-recommender/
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

Disarankan menggunakan Python 3.10 atau 3.11.

```bash
git clone https://github.com/USERNAME/REPOSITORY.git
cd REPOSITORY

python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

## Alur menjalankan proyek

### 1. Latih model

```bash
python -m src.train --model bilstm --epochs 5
```

Untuk GRU:

```bash
python -m src.train --model gru --epochs 5
```

Model terbaik disimpan di folder `models/` beserta tokenizer dan metadata label.

### 2. Evaluasi model

```bash
python -m src.evaluate --model bilstm
python -m src.evaluate --model gru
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
- **Keputusan multilabel:** label dipilih jika probabilitas melewati threshold (default 0.30).
- **Rekomendasi musik:** pemetaan emosi ke suasana/genre musik menggunakan katalog contoh lokal.

Karena satu teks dapat memiliki beberapa emosi, lapisan keluaran menggunakan `sigmoid` (bukan `softmax`) dan fungsi loss `binary_crossentropy`.

## Pengembangan lanjutan

- Lakukan tuning threshold berdasarkan validation set.
- Bandingkan BiLSTM dan GRU pada split dan preprocessing yang sama.
- Tambahkan confusion analysis per label dan kurva precision-recall.
- Ganti katalog musik contoh dengan API katalog musik yang sah/berizin.
- Untuk rekomendasi personal, tambahkan preferensi genre, bahasa, dan tempo.

## Batasan

Katalog lagu pada `src/recommender.py` adalah contoh statis, bukan integrasi layanan streaming dan bukan hasil pencarian katalog real-time. Prediksi emosi bukan diagnosis psikologis.
