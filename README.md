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

GoEmotions berisi komentar Reddit berbahasa Inggris dengan anotasi 27 kategori emosi dan satu kategori `neutral`. Skrip mengunduh [TSV resmi Google Research](https://github.com/google-research/google-research/tree/master/goemotions/data) dan memetakan label ke enam kelompok Ekman ditambah neutral dan love. Songletter memisahkan love dari joy. Setiap teks dapat memuat beberapa kelompok.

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
- **Model:** embedding → BiLSTM atau GRU → attention pooling → dense → sigmoid.
- **Keluaran:** probabilitas untuk setiap label emosi.
- **Keputusan multilabel:** mode otomatis menggunakan ambang tiap emosi dari data validasi. Ambang manual berlaku untuk semua emosi. Jika semua skor di bawah ambang, sistem memilih skor tertinggi.
- **Rekomendasi musik:** pemilihan acak hingga lima artis berbeda berdasarkan emosi dan mood lagu.

Karena satu teks dapat memiliki beberapa emosi, lapisan keluaran menggunakan `sigmoid` (bukan `softmax`) dan fungsi loss `binary_crossentropy`.

## Pengembangan lanjutan

- Uji stabilitas hasil dengan beberapa seed.
- Tambahkan confusion analysis per label dan kurva precision-recall.
- Ganti katalog musik contoh dengan API katalog musik yang sah/berizin.
- Untuk rekomendasi personal, tambahkan preferensi genre, bahasa, dan tempo.

## Batasan

Songletter membaca `data/data_moods_spotify.csv` atau file bernama sama di folder induk proyek. Katalog lokal berasal dari [Musicblogger di Kaggle](https://www.kaggle.com/datasets/musicblogger/spotify-music-data-to-identify-the-moods), dengan tambahan kolom `Link Spotify`. Lisensi tercatat Unknown. CSV tidak disertakan dalam Git. Pemetaan emosi ke mood merupakan aturan aplikasi. Prediksi emosi bukan diagnosis psikologis.
## Attention dan augmentasi seimbang

Lapisan setelah BiLSTM atau GRU mempelajari empat distribusi bobot atas token. Softmax mengabaikan padding, lalu empat ringkasan berbobot digabungkan sebelum klasifikasi sigmoid. Skor setiap emosi memakai ambang tersendiri dari data validasi. Aplikasi tidak memaksa label melalui aturan kata kunci.

Sebanyak 43.410 contoh asli dan 3.281 contoh sintetis membentuk 46.691 teks latih. Data tambahan mencakup 1.445 contoh multilabel, pasangan afirmasi dan negasi serta variasi konteks. Jumlah kemunculan per label di bagian sintetis berkisar dari 419 hingga 740, sebelumnya 24 hingga 829. Distribusi keseluruhan masih tidak seimbang. Data validasi berisi 5.426 contoh resmi.

Kedua model dilatih dari awal dengan seed 42 dan mencapai loss validasi minimum pada epoch ke-3. Perbandingan terhadap versi pooling rata-rata sebelumnya mengukur perubahan arsitektur dan data sekaligus. Bobot positif dan ambang dihitung ulang dengan metode yang sama. Pengujian berulang pada kumpulan contoh yang sama dapat membuat perkiraan kemampuan generalisasi terlalu optimistis.

| Versi | Micro-F1 | Macro-F1 | Seluruh label tepat | Tepat khusus 513 teks multilabel |
|---|---:|---:|---:|---:|
| BiLSTM sebelumnya | 58,57% | 51,73% | 43,43% | 57 |
| BiLSTM attention | 61,89% | 58,22% | 45,68% | 99 |
| GRU sebelumnya | 59,01% | 52,27% | 43,76% | 87 |
| GRU attention | 63,49% | 59,27% | 45,79% | 107 |

![F1 per emosi pada 5.427 teks uji GoEmotions](results/attention.png)

Untuk membandingkan versi, siapkan model sebelumnya beserta tokenizer dan metadata di `models/pre_attention/` dan laporan JSON sebelumnya di `results/pre_attention/`. Jalankan `python -m src.train`, `python -m src.evaluate`, `python -m src.compare`, lalu `python -m src.context_eval`. [Laporan konteks](results/context.json) mencatat 40 curhatan buatan terpisah dan 22 contoh diagnostik. Pada 40 curhatan, BiLSTM meningkat dari 18 menjadi 25 hasil tepat penuh dan GRU dari 18 menjadi 27. Tidak ada duplikat persis setelah penerjemahan, tetapi satu contoh memiliki kemiripan kosinus 0,93 dengan data latih. Sampel ini kecil dan labelnya belum divalidasi penilai lain.

### Contoh diagnostik

Persentase berikut merupakan skor sigmoid yang dibulatkan. Tanda * menandai teks yang juga ditemukan dalam data latih baru setelah normalisasi. Contoh diagnostik tidak masuk perhitungan skor 40 curhatan.

| Teks | BiLSTM lama | BiLSTM baru | GRU lama | GRU baru |
|---|---|---|---|---|
| hari ini nilai ujianku memuaskan | Joy 83% | Joy 88% | Neutral 37% | Joy 99% |
| hari ini nilai ujianku tidak memuaskan | Joy 74% | Sadness 90% | Surprise 55%, Joy 52% | Joy 41% |
| hari ini nilai ujianku kurang memuaskan | Joy 52%, Neutral 37% | Sadness 96% | Anger 42%, Neutral 39% | Sadness 98% |
| aku mencintai suamiku, tapi dia tega mengkhianatiku | Love 98%, Sadness 65% | Love 96%, Sadness 73% | Love 100% | Love 94%, Sadness 91% |
| aku mencintai suamiku, dia tidak pernah mengkhianatiku | Love 97%, Sadness 64% | Love 97%, Sadness 64% | Love 99% | Love 99%, Sadness 56% |
| aku senang lulus tapi sedih harus berpisah | Sadness 70%, Joy 61% | Sadness 97% | Sadness 81%, Joy 66% | Sadness 96%, Joy 80% |
| aku salting banget digombalin | Love 96% | Love 99% | Love 97%, Joy 59% | Love 100% |
| salting bangettt hari ini | Love 90% | Love 95% | Love 98%, Joy 63% | Love 100% |
| hari ini aku dikasih bunga sama cowoku, jadi salting | Love 98% | Love 95% | Love 89%, Sadness 62% | Love 98% |
| aku tidak pernah merasa dicintai | Love 92% | Love 96% | Sadness 61%, Love 60% | Love 77% |
| aku sudah berusaha keras, tapi tetap gagal | Sadness 73% | Sadness 72% | Sadness 92% | Sadness 85% |
| aku tidak bahagia | Joy 86% | Sadness 65% | Joy 74% | Sadness 46%, Neutral 41% |
| aku sangat bahagia | Joy 97% | Joy 94% | Joy 98% | Joy 99% |
| I am not happy with my grade. | Joy 83% | Sadness 74% | Joy 85% | Sadness 62%, Neutral 44% |
| He betrayed me. * | Sadness 76% | Sadness 86% | Sadness 89% | Sadness 93% |
| I was devastated when he betrayed me. | Sadness 87% | Sadness 96% | Sadness 96% | Sadness 96% |
| I love him, but he betrayed me. | Love 99% | Love 98%, Sadness 66% | Love 100% | Love 99%, Sadness 82% |
| I love him, he never betrayed me. | Love 99% | Love 99% | Love 100% | Love 100% |
| I am sad today. | Sadness 87% | Sadness 99% | Sadness 97% | Sadness 100% |
| I am not sad today. | Sadness 83% | Sadness 84% | Sadness 84%, Anger 34% | Neutral 71% |
| I am happy with my results. * | Joy 96% | Joy 96% | Joy 98% | Joy 98% |
| I am not happy with my results. * | Joy 87% | Sadness 89% | Joy 91% | Sadness 96% |

## Augmentasi curhatan kontekstual sebelum attention

Pada eksperimen awal, [generator](src/augment.py) menambahkan 1.547 contoh sintetis bahasa Inggris ke 43.410 teks latih. Sebanyak 1.139 contoh tambahan memiliki beberapa label, termasuk 203 dengan Cinta dan Sedih. Label berasal dari templat yang dikombinasikan secara deterministik (seed 42). Contoh tambahan tidak sama persis dengan data resmi setelah normalisasi. Tiga pasangan memiliki kemiripan kosinus setidaknya 0,90 dengan validasi atau uji berdasarkan TF-IDF n-gram karakter 3–5. Templat berulang membatasi variasi alami.

Model sebelum dan sesudah memakai pembobotan positif dari distribusi latih masing-masing, pencarian ambang Macro-F1 pada 5.426 teks validasi yang sama, serta satu seed. Kedua model baru mencapai loss validasi terendah di epoch keempat. Prediksi web memakai hasil model tanpa penggantian label berbasis kata kunci. Saat lebih dari satu emosi muncul, lagu dipilih bergantian dari tiap kategorinya.

| Model | Micro-F1 resmi | Macro-F1 resmi | Tepat penuh resmi | Tepat penuh khusus 513 teks multilabel |
|---|---:|---:|---:|---:|
| BiLSTM awal berbobot | 59,46% | 52,76% | 41,46% | 91 |
| BiLSTM augmentasi | 58,57% | 51,73% | 43,43% | 57 |
| GRU awal berbobot | 59,12% | 51,94% | 37,77% | 108 |
| GRU augmentasi | 59,01% | 52,27% | 43,76% | 87 |

![Perbandingan pada 5.427 teks uji resmi](results/augmentasi.png)

Eksperimen sebelumnya membandingkan `models/weighted8/` dan `models/pre_attention/`. [Uji Indonesia](config/context_test.tsv) memuat 40 kasus buatan dengan label acuan dari penyusun eksperimen, termasuk 18 multilabel. Semua diterjemahkan dengan jalur yang sama seperti web. Tidak ada kecocokan persis antara terjemahan dan data latih setelah normalisasi. [Rincian tiap contoh](results/pre_attention/context.json) mencatat terjemahan, kemiripan terdekat, serta label keluaran dua versi. Hasil uji kecil ini bersifat eksploratif. Data tidak dianotasi secara independen.

| Model | Micro-F1 Indonesia | Tepat penuh | Tepat penuh multilabel | Tepat penuh Cinta + Sedih |
|---|---:|---:|---:|---:|
| BiLSTM awal berbobot | 66,67% | 17/40 | 8/18 | 0/6 |
| BiLSTM augmentasi | 72,41% | 18/40 | 9/18 | 4/6 |
| GRU awal berbobot | 70,37% | 18/40 | 6/18 | 0/6 |
| GRU augmentasi | 72,73% | 18/40 | 6/18 | 0/6 |

Uji tambahan di luar 40 contoh menunjukkan BiLSTM masih memprediksi Sedih ketika pengkhianatan disangkal. Dalam contoh yang sama GRU hanya memilih Cinta untuk kedua versi kalimat. Hasil resmi menunjukkan penurunan jumlah prediksi multilabel yang tepat penuh meski ketepatan keseluruhan meningkat.

## Optimasi delapan emosi sebelum augmentasi

Setiap label positif mendapat bobot akar kuadrat dari rasio frekuensi label terbanyak terhadap frekuensi label itu di data latih, dibatasi hingga 6. Target negatif tetap berbobot 1. Model memakai binary cross-entropy berbobot dan early stopping berdasarkan loss validasi berbobot. Untuk masing-masing model, pencarian ambang dilakukan bergantian per label mulai dari 0,30, antara 0,05 dan 0,90 dengan langkah 0,01 hingga tiga putaran. Tujuannya memaksimalkan Macro-F1 pada 5.426 contoh validasi termasuk aturan skor tertinggi.

| Model | Konfigurasi | Micro-F1 | Macro-F1 | Semua label tepat |
|---|---|---:|---:|---:|
| BiLSTM | Awal | 56,72% | 35,56% | 47,71% |
| BiLSTM | Ambang saja | 53,34% | 44,40% | 36,36% |
| BiLSTM | Bobot saja | 57,50% | 50,28% | 37,50% |
| BiLSTM | Keduanya | 59,46% | 52,76% | 41,46% |
| GRU | Awal | 59,30% | 42,05% | 44,00% |
| GRU | Ambang saja | 58,89% | 49,40% | 42,01% |
| GRU | Bobot saja | 58,08% | 49,92% | 36,47% |
| GRU | Keduanya | 59,12% | 51,94% | 37,77% |

Pada 5.427 teks uji bahasa Inggris, kedua model lebih sering mengenali emosi langka tetapi juga memberi lebih banyak label tambahan yang salah. Seluruh label tepat pada 91 dari 513 teks multilabel untuk BiLSTM dan 108 dari 513 untuk GRU. Hasil diperoleh dengan satu seed. Persentase di aplikasi menunjukkan skor sigmoid per emosi, belum dikalibrasi. Terjemahan Indonesia berada di luar evaluasi ini.

![Perbandingan hasil](results/optimasi.png)

## Delapan emosi sebelum optimasi

BiLSTM dan GRU belajar delapan label. GoEmotions memuat 2.086 teks latih, 252 validasi dan 238 uji dengan label love. Label ini juga mencakup kasih sayang nonromantis.

Label di web mengikuti skor model, ambang dan pilihan skor tertinggi jika semua di bawah ambang. Input Indonesia melalui normalisasi slang dan penerjemahan lokal. Katalog [romance.csv](config/romance.csv) menambahkan 12 lagu untuk Cinta. Jika ada beberapa label, rekomendasi bergiliran mengikuti tiap emosi. Hasil dapat keliru pada sarkasme, negasi dan ungkapan sayang kepada teman atau keluarga.

| Model dan evaluasi | Micro-F1 | Macro-F1 | Semua label tepat | F1 Love |
|---|---:|---:|---:|---:|
| BiLSTM awal, 7 label | 58,25% | 33,01% | 49,20% | — |
| BiLSTM baru, 8 label | 56,72% | 35,56% | 47,71% | 75,30% |
| BiLSTM baru, disetarakan ke 7 | 57,59% | 30,35% | 49,59% | — |
| GRU awal, 7 label | 59,92% | 37,12% | 45,64% | — |
| GRU baru, 8 label | 59,30% | 42,05% | 44,00% | 73,82% |
| GRU baru, disetarakan ke 7 | 60,18% | 37,96% | 45,79% | — |

Evaluasi memakai 5.427 teks uji bahasa Inggris dan ambang 0,30. Untuk perbandingan setara, evaluasi menggabungkan love dan joy dengan operasi OR pada label rujukan dan prediksi setelah ambang diterapkan. Selisih micro-F1 terhadap model awal sebesar −0,66 poin persentase untuk BiLSTM dan +0,26 untuk GRU. Setiap konfigurasi diuji satu kali dengan seed 42. Kedua model baru mencapai loss validasi minimum pada epoch keempat. F1 fear tetap rendah (BiLSTM 1,98%, GRU 0%).

![F1 delapan label sebelum optimasi](results/baseline8/perbandingan.png)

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

![F1 per emosi dan loss validasi](results/baseline7/perbandingan.png)

Micro-F1 menggabungkan keputusan dari seluruh label. Macro-F1 memberi bobot sama pada setiap kategori. Skor tepat penuh mensyaratkan semua label benar tanpa tambahan. BiLSTM lebih sering tepat penuh secara keseluruhan, sedangkan GRU mengenali lebih banyak label benar dan lebih sering tepat pada teks dengan emosi campuran. Contoh uji manual di Streamlit untuk “I'm so happy and so sad at the same time.” menghasilkan sadness pada BiLSTM dan sadness serta joy pada GRU.

Dari 5.427 teks uji, 42 juga muncul pada data latih setelah penyeragaman huruf dan penghapusan spasi tepi. Pada 5.385 teks sisanya, micro-F1 BiLSTM sebesar 58,06% dan GRU 59,75%.

Hasil ini berasal dari satu kali percobaan per arsitektur pada konfigurasi akhir. F1 GRU untuk fear dan disgust masih nol. Data uji memuat 98 contoh fear dan 123 disgust, jauh lebih sedikit dibandingkan 2.104 joy. Prioritas berikutnya adalah menentukan ambang tiap emosi menggunakan data validasi. Evaluasi ini mengukur prediksi emosi, belum mengukur kecocokan lagu.
