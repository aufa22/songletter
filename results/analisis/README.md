# Songletter | Evaluasi BiLSTM Attention dan GRU Attention

[Unduh lima grafik dalam PDF](Songletter.pdf) · [Statistik dan riwayat loss](stats.json) · [Prediksi per ID teks uji](predictions.csv)

**GRU lebih baik secara keseluruhan pada pengujian ini.** Micro-F1 naik 1,60 poin persentase dibanding BiLSTM, tetapi GRU hanya mencocokkan seluruh label pada enam teks lebih banyak. Keduanya masih sering menambah label Netral serta melewatkan bagian dari emosi campuran.

## 1. Data yang dievaluasi

![Distribusi label](distribusi.png)

GoEmotions memiliki 54.263 teks berbahasa Inggris. Pemetaan Songletter mengelompokkan 27 emosi dan Netral menjadi delapan label, dengan Cinta dipisahkan dari Senang. Sebanyak 5.397 teks memiliki lebih dari satu label setelah pemetaan. Satu teks bisa menyumbang ke beberapa batang.

| Label | Latih asli | Sintetis | Validasi | Uji |
|---|---:|---:|---:|---:|
| Senang | 15.842 | 740 | 2.028 | 1.923 |
| Sedih | 3.263 | 740 | 390 | 379 |
| Marah | 5.579 | 560 | 717 | 726 |
| Takut | 726 | 547 | 105 | 98 |
| Terkejut | 5.367 | 515 | 624 | 677 |
| Jijik | 793 | 465 | 97 | 123 |
| Netral | 14.219 | 419 | 1.766 | 1.787 |
| Cinta | 2.086 | 740 | 252 | 238 |
| **Jumlah baris teks** | **43.410** | **3.281** | **5.426** | **5.427** |

Senang muncul sekitar 21 kali lebih sering daripada Takut pada data asli. Augmentasi menambah contoh konteks dan pembobotan memberi bobot lebih besar pada kesalahan untuk label positif yang jarang. Ketimpangan tetap ada. Label yang paling jarang pun belum tentu paling sulit, misalnya F1 Takut lebih tinggi daripada Marah.

## 2. Mengapa mengambil bobot epoch ke-3?

![Kurva loss](loss.png)

Kedua model memakai weighted binary cross-entropy. Loss latih mengukur kesalahan selama pembaruan bobot. Loss validasi dihitung pada data terpisah tanpa pembaruan bobot.

| Model | Latih epoch 3 → 5 | Validasi epoch 3 → 5 |
|---|---:|---:|
| BiLSTM | 0,2781 → 0,2114 | 0,3092 → 0,3474 |
| GRU | 0,2693 → 0,2073 | 0,3001 → 0,3421 |

Setelah epoch 3, kedua model makin cocok dengan data latih sementara performa validasi memburuk. Ini indikasi overfitting. Early stopping dengan patience 2 menghentikan pelatihan setelah epoch 5 dan memulihkan bobot dengan loss validasi terendah. Ambang setiap emosi kemudian disetel pada validasi. Jika semua skor di bawah ambang, aplikasi mengambil satu skor tertinggi.

## 3. Hasil uji pada 5.427 teks resmi

| Metrik | BiLSTM | GRU |
|---|---:|---:|
| Micro-F1 | 61,89% | 63,49% |
| Macro-F1 | 58,22% | 59,27% |
| Presisi mikro | 56,71% | 57,78% |
| Recall mikro | 68,11% | 70,46% |
| Exact match | 45,68% | 45,79% |
| Hamming loss ↓ | 11,50% | 11,11% |
| Tepat pada teks satu label | 2.380 / 4.914 | 2.378 / 4.914 |
| Tepat pada teks multilabel | 99 / 513 | 107 / 513 |

Micro-F1 menggabungkan keputusan semua label sebelum menghitung F1. Macro-F1 merata-ratakan F1 delapan emosi dengan bobot sama. Exact match mensyaratkan kesamaan seluruh kumpulan label. Hamming loss menghitung proporsi keputusan salah dari 5.427 × 8 keputusan, sehingga lebih rendah lebih baik.

Pada teks multilabel, kedua model hanya tepat sepenuhnya pada 19,30% dan 20,86% teks. Sebagai contoh, jika targetnya Cinta dan Sedih sementara model hanya mengeluarkan Cinta, prediksi mendapat satu TP dan satu FN, tetapi exact match bernilai nol.

![Perbandingan F1](f1.png)

GRU meningkatkan recall keseluruhan sebesar 2,35 poin persentase. Misalnya, GRU menangkap 1.510 dari 1.923 label Senang, dibanding 1.360 oleh BiLSTM. Konsekuensinya, prediksi Senang yang berlebih juga meningkat dari 419 menjadi 618. Pada Sedih, GRU mengurangi FP dari 203 menjadi 131 dan melewatkan tiga kasus lebih banyak. F1 Sedih tetap naik dari 51,72% ke 56,34%.

## 4. Cara membaca confusion matrix

Setiap emosi diuji sebagai keputusan ya atau tidak pada semua 5.427 teks. Baris adalah anotasi aktual, kolom adalah prediksi. TP berarti label terdeteksi dengan tepat, TN berarti label memang tidak ada dan tidak dipilih, FP berarti label berlebih, FN berarti label terlewat. Jumlah TN bisa sangat besar untuk emosi langka.

![Matriks BiLSTM](matrix_bilstm.png)

![Matriks GRU](matrix_gru.png)

- **Netral paling sering ditambahkan secara keliru.** BiLSTM menghasilkan 1.389 FP dan GRU 1.465 FP. Sebanyak 489 dan 539 di antaranya berasal dari teks berlabel Senang saja. Prediksi Netral dapat muncul sendirian maupun bersama label lain. Pemilihan skor tertinggi saat tidak ada label lolos hanya terjadi pada 36 dan 56 teks, sehingga mekanisme itu saja tidak cukup menjelaskan jumlah FP Netral.
- **Jijik sering terlewat.** Dari 123 kasus, BiLSTM menemukan 55 dan GRU 42. GRU lebih jarang salah menambahkan Jijik (27 vs 61 FP), tetapi melewatkan 81 kasus. Ini contoh kompromi antara presisi dan recall.
- **Cinta paling kuat menurut F1.** GRU mendeteksi 201 dari 238 kasus dan membuat 64 FP. BiLSTM mendeteksi 195 dan membuat 73 FP. Keberhasilan menangkap Cinta belum menjamin bahwa emosi pendampingnya juga tepat.
- **Netral bisa berdampingan dengan emosi lain dalam anotasi.** Hal ini terjadi pada 181 teks uji, sedangkan BiLSTM dan GRU memprediksi kombinasi demikian pada 1.325 dan 1.399 teks. Bila dilakukan optimasi berikutnya, evaluasi presisi dan recall Netral pada validasi sebelum mengubah ambang. Menghapus Netral dengan aturan mutlak berisiko membuang sebagian target yang sah.

## 5. Contoh kesalahan pada curhatan Indonesia

Contoh berikut diambil dari [uji diagnostik terdahulu](../context.json) berisi 40 curhatan buatan dengan target manual. Versi yang digunakan adalah bilstm_after dan gru_after pada laporan Attention. Teks diproses melalui penerjemah. Hasil dapat dipengaruhi terjemahan dan klasifikasi sekaligus.

| Curhatan | Target | BiLSTM | GRU |
|---|---|---|---|
| Aku mencintai dia dan dia tidak pernah mengkhianatiku | Cinta | Cinta, Sedih | Cinta |
| Aku masih sayang pacarku tapi dia mendua dan hatiku remuk | Cinta, Sedih | Cinta, Sedih | Cinta |
| Aku nggak sedih kok malah bahagia banget | Senang | Sedih | Senang, Sedih |
| Aku cinta dia tapi aku marah karena dia terus mengatur hidupku | Cinta, Marah | Cinta | Cinta |

Kasus pertama dan ketiga memperlihatkan kesulitan pada negasi. Pada kasus kedua dan keempat, model mengenali Cinta tetapi dapat kehilangan emosi lain. Untuk pengguna, kesalahan ini bisa menyebabkan daftar lagu terlalu romantis meskipun curhatannya juga berisi kekecewaan atau kemarahan.

Micro-F1 diagnostik mencapai 79,28% untuk BiLSTM dan 83,48% untuk GRU. Contoh sedikit, beberapa mirip pola sintetis, dan pernah dipakai berulang kali. Hasil tersebut belum mewakili seluruh pengguna Indonesia. Evaluasi ini juga belum mengukur kepuasan pendengar terhadap lagu.

## 6. Batas kesimpulan dan reproduksi

Hasil memakai satu seed (42), satu pembagian resmi, dan ambang per model. Perbedaan skor saja belum membuktikan bahwa suatu arsitektur selalu lebih baik. Data uji pernah digunakan untuk membandingkan beberapa eksperimen sehingga hasil akhir perlu dibaca sebagai evaluasi komparatif.

Jalankan dari akar repository dengan dua checkpoint Attention, tokenizer, metadata, CSV riwayat pelatihan dan hasil evaluasi asli pada lokasi standar. Perintah pertama memeriksa enam metrik terhadap hasil tersimpan. Perintah kedua menggambar grafik tanpa melatih ulang model.

```powershell
.\.venv\Scripts\python.exe -m src.attention_audit
.\.venv\Scripts\python.exe -m src.attention_plots
```
