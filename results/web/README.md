# Uji web Songletter

Chrome lokal pada lebar 320, 390, 760, 768, 1024 dan 1366 piksel. Pada keenam lebar, kolom teks, judul, tombol dan ambang tidak saling menimpa. Halaman tidak melebar melebihi viewport. Hasil tampil satu kolom sampai 760 piksel dan dua kolom mulai 761 piksel. Pengujian menggunakan simulasi ukuran layar.

[HP kecil](songletter-320.png) · [HP](songletter-390.png) · [Tablet](songletter-768.png) · [Laptop](songletter-1366.png)

Contoh input sintetis “Aku salting banget digombalin hari ini” menghasilkan 10 tautan unik dan 10 URL sampul. Klik pertama membuka Polaroid Girl dari Soft Velvet Lounge di Spotify. Judul yang muncul dapat berubah pada pengulangan karena pemilihan acak. Pemutaran audio tidak diuji.

Jalankan dari folder proyek dengan lingkungan Python proyek yang aktif.

```powershell
python -m unittest test_web test_catalog test_contrast
```

Delapan tes lulus. Uji web memakai checkpoint dan penerjemah lokal. Kegagalan permintaan sampul dan katalog hilang disimulasikan dalam tes. Tidak ada perubahan bobot model. Ukuran input dibatasi 800 karakter, lalu model membaca hingga 32 token setelah praproses bahasa Inggris.

Sebelum publikasi, verifikasi izin katalog, ketersediaan bobot dan penerjemah pada server, lalu ulangi pengujian pada URL publik.
