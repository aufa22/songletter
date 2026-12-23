# Songletter | Attention dan pelatihan kontras

## GoEmotions · 5.427 teks uji

| Model | Versi | Micro F1 | Macro F1 | Semua label tepat | Presisi | Recall | Epoch terbaik |
|---|---|---:|---:|---:|---:|---:|---:|
| bilstm | Attention | 61.89% | 58.22% | 45.68% | 56.71% | 68.11% | 3 |
| bilstm | Kontras | 61.60% | 56.63% | 44.54% | 55.93% | 68.56% | 3 |
| gru | Attention | 63.49% | 59.27% | 45.79% | 57.78% | 70.46% | 3 |
| gru | Kontras | 61.96% | 58.33% | 43.93% | 55.30% | 70.43% | 2 |

## Curhatan Indonesia

Setiap hitungan mensyaratkan seluruh label tepat tanpa label tambahan. Satu pasangan berhasil bila kedua kalimatnya tepat.

| Model | 7 utama | 5 variasi lama | 20 tambahan | Pasangan lengkap | 40 konteks lama | Micro F1 konteks lama |
|---|---:|---:|---:|---:|---:|---:|
| bilstm_attention | 2/7 | 4/5 | 14/20 | 5/10 | 25/40 | 79.28% |
| bilstm_contrast | 5/7 | 5/5 | 17/20 | 8/10 | 25/40 | 80.36% |
| gru_attention | 5/7 | 3/5 | 15/20 | 5/10 | 27/40 | 83.48% |
| gru_contrast | 5/7 | 5/5 | 15/20 | 5/10 | 23/40 | 80.00% |

## Setelah mengeluarkan contoh yang pernah dilatih

Dua terjemahan cocok dengan data latih. Seluruh pasangan yang memuat salah satu contoh tersebut dikeluarkan dari hitungan pasangan di bawah.

| Model | Utama | Tambahan | Pasangan lengkap |
|---|---:|---:|---:|
| bilstm_attention | 2/6 | 13/19 | 4/9 |
| bilstm_contrast | 4/6 | 16/19 | 7/9 |
| gru_attention | 4/6 | 14/19 | 4/9 |
| gru_contrast | 4/6 | 14/19 | 4/9 |

## Metode dan batasan

Kedua arsitektur tetap memakai empat kepala attention. Data awal berisi 43.410 teks GoEmotions dan 3.281 contoh sintetis. Eksperimen menambahkan 929 pasangan sintetis (1.858 teks) khusus data latih. Setiap pasangan tetap bersama saat pengacakan.

Loss utama memakai weighted binary cross-entropy. Untuk label berbeda, penalti kuadrat berlaku jika selisih skor ke arah target kurang dari 0,5. Untuk label positif bersama, penalti berupa kuadrat selisih skor. Bobot penalti 0,35. Validasi memakai loss utama saja. Ambang tiap label ditentukan melalui validasi, dengan cadangan skor tertinggi jika tidak ada yang lolos.

Satu seed (42). Augmentasi dan loss berubah bersamaan sehingga kontribusi masing-masing belum terpisah. Label curhatan adalah perkiraan untuk diagnosis. Pola kalimat bisa mirip data sintetis. Tanda * berarti terjemahan yang dinormalisasi ada di data latih.

Angka pada tabel berikut adalah skor sigmoid per label. Skor dapat berjumlah lebih dari 100%. Lihat [data lengkap](context.json) untuk seluruh skor dan terjemahan.

## Tujuh contoh utama

| Curhatan | Target | BiLSTM awal | BiLSTM kontras | GRU awal | GRU kontras |
|---|---|---|---|---|---|
| Aku mencintainya dan dia tidak pernah mengkhianatiku * | Cinta | Cinta 98%, Sedih 56% | Cinta 99% | Cinta 100% | Cinta 98% |
| Aku mencintainya tetapi dia mengkhianatiku | Cinta, Sedih | Cinta 97%, Sedih 71% | Cinta 99%, Sedih 97% | Cinta 97%, Sedih 92% | Cinta 99%, Sedih 96% |
| Dia tidak pernah ada saat aku membutuhkannya | Sedih | Netral 78% | Netral 65% | Netral 88% | Netral 57%, Sedih 53% |
| Nilai ujianku kurang memuaskan | Sedih | Senang 80%, Sedih 68% | Senang 87%, Sedih 57% | Senang 85%, Sedih 66% | Senang 83%, Sedih 53% |
| Aku senang lulus tapi sedih harus berpisah | Senang, Sedih | Sedih 97% | Sedih 88%, Senang 58% | Sedih 96%, Senang 80% | Sedih 88%, Senang 80% |
| Aku salting banget habis digombalin | Cinta | Cinta 94% | Cinta 97% | Cinta 99% | Cinta 98% |
| Aku tidak lagi merasa takut | Netral | Takut 90% | Netral 64% | Netral 33% | Netral 83% |

## Variasi lama

| Curhatan | Target | BiLSTM awal | BiLSTM kontras | GRU awal | GRU kontras |
|---|---|---|---|---|---|
| aku mencintai suamiku, dia tidak pernah mengkhianatiku | Cinta | Cinta 97%, Sedih 64% | Cinta 99% | Cinta 99%, Sedih 56% | Cinta 98% |
| aku mencintai suamiku, tapi dia tega mengkhianatiku | Cinta, Sedih | Cinta 96%, Sedih 73% | Cinta 99%, Sedih 98% | Cinta 94%, Sedih 91% | Cinta 99%, Sedih 97% |
| hari ini nilai ujianku tidak memuaskan | Sedih | Sedih 90% | Sedih 98% | Senang 41% | Sedih 94% |
| hari ini nilai ujianku kurang memuaskan | Sedih | Sedih 96% | Sedih 99% | Sedih 98% | Sedih 95% |
| hari ini nilai ujianku memuaskan | Senang | Senang 88% | Senang 94% | Senang 99% | Senang 98% |

## Sepuluh pasangan tambahan

| Curhatan | Target | BiLSTM awal | BiLSTM kontras | GRU awal | GRU kontras |
|---|---|---|---|---|---|
| Aku takut naik lift sendirian | Takut | Takut 98% | Takut 99% | Takut 99% | Takut 98% |
| Aku tidak takut naik lift sendirian | Netral | Netral 64% | Netral 79% | Netral 63% | Netral 70% |
| Aku sedih saat mendengar kabar itu | Sedih | Sedih 99% | Sedih 99% | Sedih 99% | Sedih 99% |
| Aku sama sekali tidak sedih saat mendengar kabar itu | Netral | Sedih 97% | Sedih 93% | Sedih 90% | Sedih 83%, Terkejut 38% |
| Aku bahagia tinggal di sini | Senang | Senang 93% | Senang 96% | Senang 99% | Senang 98% |
| Aku tidak bahagia tinggal di sini | Sedih | Sedih 47% | Sedih 89% | Sedih 54%, Netral 37% | Sedih 61%, Netral 40% |
| Aku marah waktu dia membatalkan janji | Marah | Marah 80% | Marah 68%, Netral 33% | Marah 92% | Marah 89% |
| Aku nggak marah waktu dia membatalkan janji | Netral | Marah 87% | Marah 79% | Marah 93% | Marah 84% |
| Aku masih mencintai istriku meski dia membohongiku | Cinta, Sedih | Cinta 98%, Sedih 63% | Cinta 100%, Sedih 93% | Cinta 98%, Sedih 71% | Cinta 98%, Sedih 91% |
| Aku masih mencintai istriku dan dia tidak pernah membohongiku * | Cinta | Cinta 99% | Cinta 100% | Cinta 100% | Cinta 99% |
| Aku senang karena ayah selalu mendukung pilihanku | Senang | Senang 98% | Senang 100% | Senang 98% | Senang 98% |
| Aku kecewa karena ayah tidak pernah mendukung pilihanku | Sedih | Sedih 96% | Sedih 98% | Sedih 98% | Sedih 96% |
| Aku masih takut pada suara petir | Takut | Takut 97% | Takut 99% | Takut 99% | Takut 99% |
| Aku sudah tidak takut lagi pada suara petir | Netral | Marah 52%, Netral 43% | Netral 61% | Marah 59%, Netral 28% | Netral 70%, Marah 31% |
| Aku puas dengan hasil kerja kelompok kami | Senang | Senang 92% | Senang 96% | Senang 99% | Senang 96% |
| Aku kurang puas dengan hasil kerja kelompok kami | Sedih | Sedih 84% | Sedih 94% | Sedih 76%, Netral 25% | Sedih 57%, Netral 41% |
| Aku senang pindah rumah tapi sedih meninggalkan tetangga | Senang, Sedih | Sedih 96% | Sedih 83%, Senang 63% | Sedih 95%, Senang 82% | Sedih 88%, Senang 76% |
| Aku senang pindah rumah dan tidak sedih meninggalkan tetangga | Senang | Sedih 67%, Senang 49% | Senang 80% | Senang 95% | Senang 93% |
| Aku sedih karena tidak pernah diajak bermain | Sedih | Sedih 99% | Sedih 99% | Sedih 99% | Sedih 97% |
| Aku tidak sedih karena akhirnya diajak bermain dan aku senang | Senang | Sedih 92% | Senang 77% | Senang 82% | Senang 90% |

## Konteks lama

| Curhatan | Target | BiLSTM awal | BiLSTM kontras | GRU awal | GRU kontras |
|---|---|---|---|---|---|
| sayang banget sama istriku yang selalu sabar | Cinta | Sedih 77% | Netral 38% | Sedih 74% | Sedih 76% |
| aku masih jatuh cinta sama orang yang sama | Cinta | Cinta 95% | Cinta 96% | Cinta 99% | Cinta 98% |
| setiap dia manggil aku cantik aku langsung salting | Cinta | Cinta 96% | Cinta 98% | Cinta 99% | Cinta 97% |
| tadi pipiku merah karena dirayu gebetan | Cinta | Netral 55% | Netral 57% | Netral 53% | Netral 35% |
| aku mencintai dia dan dia tidak pernah mengkhianatiku | Cinta | Cinta 99%, Sedih 50% | Cinta 99% | Cinta 100% | Cinta 99% |
| aku kehilangan sahabat terbaikku bulan lalu | Sedih | Sedih 62% | Sedih 94% | Sedih 81%, Senang 33% | Sedih 87% |
| aku nangis sendirian di kamar kos semalam | Sedih | Sedih 91% | Sedih 97% | Sedih 93% | Sedih 81% |
| dia selingkuh dan aku merasa hancur | Sedih | Sedih 95% | Sedih 100% | Sedih 97% | Sedih 86% |
| kangen banget suasana rumah sampai rasanya pengen nangis | Sedih | Sedih 96% | Sedih 100% | Sedih 96% | Sedih 94%, Cinta 33% |
| akhirnya lolos seleksi beasiswa juga | Senang | Senang 83% | Senang 75% | Senang 52% | Senang 48%, Netral 42% |
| aku seneng banget bisa liburan bareng teman | Senang | Senang 91% | Senang 96% | Senang 98% | Senang 97% |
| aku nggak sedih kok malah bahagia banget | Senang | Sedih 94% | Sedih 74%, Senang 62% | Sedih 53%, Senang 52% | Senang 61%, Sedih 49% |
| aku marah karena hasil kerjaku diambil orang | Marah | Marah 82% | Marah 79% | Marah 95% | Marah 84% |
| kesal banget dia datang terlambat lagi | Marah | Sedih 93% | Sedih 96% | Sedih 95% | Sedih 92% |
| aku takut besok gak bisa jawab pertanyaan dosen | Takut | Takut 98% | Takut 99% | Takut 99% | Takut 98% |
| aku panik dengar langkah kaki di belakangku | Takut | Sedih 44% | Sedih 45% | Sedih 54% | Sedih 36% |
| aku jijik melihat kecoa di dalam gelasku | Jijik | Jijik 96% | Jijik 97%, Marah 37% | Jijik 98% | Jijik 96%, Marah 39% |
| bau sampah itu bikin aku mual | Jijik | Marah 72%, Jijik 62% | Marah 67% | Marah 67% | Jijik 60%, Marah 51% |
| aku kaget ternyata dia sudah pindah ke luar negeri | Terkejut | Terkejut 97% | Terkejut 86% | Terkejut 98% | Terkejut 95% |
| nggak nyangka ternyata kita satu sekolah | Terkejut | Netral 54% | Netral 75% | Netral 53%, Terkejut 38% | Netral 56% |
| aku naik bus jam tujuh pagi | Netral | Netral 73% | Netral 88% | Netral 72% | Netral 68% |
| besok ada rapat di ruang sebelah | Netral | Netral 75% | Netral 83% | Netral 80% | Netral 70% |
| aku masih sayang pacarku tapi dia mendua dan hatiku remuk | Cinta, Sedih | Cinta 98%, Sedih 58% | Cinta 99% | Cinta 99% | Cinta 98% |
| dia membohongiku berkali-kali dan aku sedih karena masih mencintainya | Cinta, Sedih | Sedih 84%, Cinta 46% | Sedih 99%, Cinta 98% | Cinta 95%, Sedih 90% | Sedih 93%, Cinta 64% |
| aku cinta istriku tapi rasanya sakit sekali setelah diselingkuhi | Cinta, Sedih | Cinta 96%, Sedih 82% | Cinta 98%, Sedih 97% | Cinta 94%, Sedih 93% | Sedih 96%, Cinta 90% |
| aku menangis saat membaca pesan perpisahan dari orang yang kucintai | Cinta, Sedih | Cinta 75%, Sedih 72% | Cinta 96%, Sedih 72% | Cinta 76%, Sedih 73% | Sedih 64%, Cinta 60% |
| aku sangat menyayanginya meski dia menghancurkan kepercayaanku | Cinta, Sedih | Cinta 98%, Sedih 51% | Cinta 99% | Cinta 99% | Cinta 96%, Sedih 56% |
| aku patah hati ditinggal menikah padahal aku masih cinta | Cinta, Sedih | Cinta 76% | Cinta 91% | Sedih 83%, Cinta 81% | Sedih 78% |
| tadi aku salting dan bahagia banget waktu gebetanku mengajakku jalan | Cinta, Senang | Cinta 96%, Senang 74% | Cinta 99%, Senang 60% | Cinta 99%, Senang 80% | Cinta 97%, Senang 86% |
| senang banget bisa menghabiskan akhir pekan sama orang yang aku cintai | Cinta, Senang | Cinta 98%, Senang 64% | Cinta 97%, Senang 68% | Cinta 98%, Senang 59% | Cinta 92%, Senang 73% |
| aku sayang dia dan bahagia akhirnya bisa bertemu lagi | Cinta, Senang | Cinta 99%, Senang 68% | Cinta 99%, Senang 80% | Cinta 99%, Senang 66% | Cinta 97%, Senang 80% |
| aku cinta dia tapi aku marah karena dia terus mengatur hidupku | Cinta, Marah | Cinta 98% | Cinta 99% | Cinta 99% | Cinta 97% |
| sakit hati dan marah waktu tahu temanku menyebarkan rahasiaku | Marah, Sedih | Netral 64% | Sedih 45%, Netral 44% | Marah 82%, Netral 30% | Netral 47%, Marah 41% |
| aku bahagia diterima kuliah tapi sedih harus pindah kota | Senang, Sedih | Sedih 93%, Senang 58% | Senang 86%, Sedih 63% | Sedih 92%, Senang 75% | Sedih 87%, Senang 71% |
| senang melihat teman menikah tapi aku sedih teringat almarhum ibuku | Senang, Sedih | Sedih 95% | Sedih 94% | Sedih 96%, Senang 34% | Sedih 97% |
| aku senang dapat kerja tapi takut tidak mampu | Takut, Senang | Takut 92%, Senang 50% | Takut 88%, Senang 57% | Takut 93%, Senang 77% | Takut 93%, Senang 69% |
| aku takut kehilangan orang yang kusayangi | Takut, Cinta | Takut 97% | Takut 99% | Takut 96% | Takut 99% |
| aku terkejut sekaligus bahagia saat namaku diumumkan sebagai pemenang | Senang, Terkejut | Terkejut 88% | Terkejut 79%, Senang 35% | Terkejut 92%, Senang 69% | Terkejut 91%, Senang 42% |
| aku sedih dan takut harus menghadapi semuanya sendirian | Takut, Sedih | Takut 99% | Takut 100%, Sedih 52% | Takut 95%, Sedih 67% | Takut 97% |
| aku marah dan jijik saat melihat dia meludah ke makanan | Marah, Jijik | Jijik 91%, Marah 81% | Jijik 93%, Marah 76% | Jijik 96%, Marah 86% | Jijik 87%, Marah 84% |
