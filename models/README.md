# Model final Songletter

Setiap arsitektur memiliki bobot dan arsitektur Keras (.keras), kosakata (_tokenizer.json), urutan label dan ambang per kelas (_metadata.json), serta riwayat loss (_history.csv). Aplikasi memuat tiga berkas pertama untuk setiap model. Gunakan berkas dari sesi pelatihan yang sama.

Kedua checkpoint memprediksi delapan label. Web memilih enam label sebelum menerapkan ambang. Pelatihan standar menimpa checkpoint di sini. Eksperimen dengan opsi --contrast menulis ke subfolder lokal terpisah.

[Lihat analisis kedua model](../results/analisis/README.md)
