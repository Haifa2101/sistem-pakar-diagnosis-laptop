# Sistem Pakar Diagnosis Kerusakan Laptop/PC

Aplikasi sistem pakar berbasis aturan untuk mendiagnosis kerusakan laptop/PC secara awal menggunakan metode **Forward Chaining** dan **Certainty Factor (CF)**, dengan antarmuka web interaktif menggunakan **Streamlit**.

## 1. Identitas

| | |
|---|---|
| Nama | Haifa Auliatul Pynkan |
| NIM | 241011401848 |
| Kelas | 05TPLP012 |
| Mata Kuliah | Kecerdasan Buatan / Sistem Pakar |
| Domain | Diagnosis kerusakan laptop/PC |

**Ringkasan fungsi:** pengguna memilih gejala yang dialami beserta tingkat keyakinannya. Aplikasi menghitung tingkat kepastian (12 jenis kerusakan, 20 gejala, 41 aturan), menampilkan peringkat kerusakan, aturan yang aktif, jejak perhitungan, serta saran perbaikan.

> **Disclaimer:** aplikasi ini bersifat edukatif dan untuk diagnosis awal. Nilai CF pakar merupakan **estimasi penulis** berdasarkan referensi umum troubleshooting hardware dan jurnal rujukan, **belum divalidasi oleh teknisi/pakar**. Hasil bukan pengganti pemeriksaan teknisi profesional.

## 2. Teknologi dan Cara Menjalankan

**Prasyarat:** Python 3.9 atau lebih baru, dan pip.

```bash
# 1. Masuk ke folder proyek
cd sistem-pakar-diagnosis-laptop

# 2. (Opsional, disarankan) buat virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Pasang dependensi
pip install -r requirements.txt

# 4. Jalankan aplikasi
streamlit run app/main.py
```

Aplikasi terbuka otomatis di `http://localhost:8501`.

**Menjalankan pengujian otomatis** (tidak butuh Streamlit):

```bash
python tests/run_tests.py
```

### Struktur proyek

```
sistem-pakar-diagnosis-laptop/
├── README.md
├── requirements.txt
├── knowledge_base/
│   ├── symptoms.json        # daftar gejala
│   ├── damages.json         # daftar kerusakan, deskripsi, saran perbaikan
│   └── rules.json           # aturan IF-THEN + CF pakar
├── engine/
│   ├── inference_engine.py  # muat/validasi KB, forward chaining, hitung CF
│   └── explanation.py       # penjelasan hasil & skala keyakinan
├── app/
│   └── main.py              # antarmuka Streamlit
└── tests/
    ├── test_cases.json      # data skenario uji
    └── run_tests.py         # pengujian otomatis
```

Pemisahan tanggung jawab: **data** (`knowledge_base/`) terpisah dari **logika** (`engine/`) dan **antarmuka** (`app/`). Menambah gejala/aturan cukup mengedit file JSON tanpa mengubah kode.

## 3. Basis Pengetahuan

### 3.1 Sumber rujukan

1. Anggara, Y. A. R., Wibowo, S. A., & Pranoto, Y. A. *Sistem Pakar Diagnosa Kerusakan Laptop Berbasis Forward Chaining dan Certainty Factor.* https://jurnal.uns.ac.id/ijai/article/view/95556
2. Novitasari, Arafiyah, R., & Mulyono. *Sistem Pakar Diagnosa Kerusakan Laptop Menggunakan Metode Naive Bayes-Certainty Factor Berbasis Website.* J-KOMA. DOI: 10.21009/j-koma.v2i1.47272
3. Mulyono, H., Darman, R. A., & Ramadhan, G. (2020). *Sistem Pakar Diagnosa Kerusakan pada Laptop Menggunakan Metode Certainty Factor.* JIPI. DOI: 10.29100/jipi.v5i2.1708
4. Pratama, H. S., Putri, M., Roby, M., & Tusakdiyah, S. H. (2022). *Sistem Pakar Diagnosa Kerusakan Laptop atau Komputer Menggunakan Metode Forward Chaining.* JEKIN. DOI: 10.58794/jekin.v2i1.100
5. Mijasari, F. (2019). *Sistem Pakar Troubleshooting Kerusakan Komputer dengan Menggunakan Metode Certainty Factor Berbasis Web.* Jurnal SAINTEK, Vol. 1 No. 1.
6. Laksana, T. G., Iskandar, A. R., & Wan Ahmad, W. N. (2024). *Comparison of CPU Damage Prediction Accuracy Between Certainty Factor and Forward Chaining Techniques.* Jurnal Pekommas 9(1). DOI: 10.56873/jpkm.v9i1.5531
7. Panduan servis/manual resmi produsen laptop (kode beep dan indikator LED) sebagai pelengkap.

**Catatan metodologi:** jurnal di atas dijadikan rujukan domain dan metode. Pemilihan pasangan gejala-kerusakan dan nilai CF pakar disusun penulis sebagai estimasi, dengan prinsip: **0.8-0.9** untuk gejala khas (spesifik ke satu kerusakan), **0.4-0.6** untuk gejala umum yang muncul di beberapa kerusakan, **0.2-0.3** untuk gejala lemah/tidak spesifik.

### 3.2 Daftar gejala (20)

| Kode | Gejala |
|---|---|
| G01 | Laptop tidak menyala sama sekali (tanpa lampu indikator) |
| G02 | Lampu indikator menyala tetapi layar tidak menampilkan apa pun |
| G03 | Bunyi beep berulang saat dinyalakan |
| G04 | Sering muncul blue screen (BSOD) |
| G05 | Restart/mati sendiri secara tiba-tiba |
| G06 | Bodi laptop terasa sangat panas |
| G07 | Kipas berisik atau berputar kencang terus-menerus |
| G08 | Performa sangat lambat/lemot |
| G09 | Booting/membuka file sangat lama atau terdengar bunyi klik dari hard disk |
| G10 | Muncul pesan "No bootable device" / "Operating system not found" |
| G11 | Baterai cepat habis |
| G12 | Laptop hanya hidup saat charger tersambung |
| G13 | Indikator charging tidak menyala / baterai tidak terisi |
| G14 | Layar bergaris, berkedip, atau muncul artefak |
| G15 | Layar gelap, tetapi masih terlihat bayangan samar |
| G16 | Layar berkedip atau mati saat engsel digerakkan |
| G17 | Muncul iklan/popup tidak wajar atau program asing |
| G18 | Windows gagal booting / terjebak loop perbaikan otomatis |
| G19 | Sebagian tombol keyboard tidak berfungsi / kursor bergerak sendiri |
| G20 | Wi-Fi tidak terdeteksi atau sering terputus |

### 3.3 Daftar kerusakan (12)

| Kode | Kerusakan | Deskripsi |
|---|---|---|
| K01 | RAM bermasalah | Modul memori (RAM) rusak, kotor, atau tidak terpasang dengan baik. |
| K02 | Hard disk/SSD bermasalah | Media penyimpanan mengalami bad sector, kerusakan fisik, atau terdeteksi tidak sehat. |
| K03 | Overheating (kipas/pasta termal) | Pendinginan tidak optimal karena debu, kipas lemah, atau thermal paste mengering. |
| K04 | Baterai drop/rusak | Kapasitas baterai menurun drastis karena usia pakai atau siklus pengisian. |
| K05 | Charger/adaptor/port DC rusak | Adaptor, kabel, atau port DC tidak menyalurkan daya dengan baik. |
| K06 | VGA/GPU bermasalah | Kartu grafis atau chip grafis mengalami gangguan driver maupun kerusakan fisik. |
| K07 | Layar LCD/kabel fleksibel rusak | Panel layar, backlight, atau kabel fleksibel penghubung layar mengalami gangguan. |
| K08 | Motherboard bermasalah | Papan induk mengalami gangguan komponen (IC, jalur daya, atau kapasitor). |
| K09 | Sistem operasi corrupt | File sistem operasi rusak akibat update gagal, mati mendadak, atau file hilang. |
| K10 | Malware/virus | Perangkat lunak berbahaya mengganggu performa dan perilaku sistem. |
| K11 | Keyboard/touchpad rusak | Keyboard atau touchpad mengalami gangguan fisik, kotor, atau driver bermasalah. |
| K12 | Modul Wi-Fi bermasalah | Kartu Wi-Fi, antena, atau driver jaringan nirkabel mengalami gangguan. |

### 3.4 Aturan IF-THEN dan CF pakar (41 aturan)

| ID | IF (gejala) | THEN (kerusakan) | CF pakar |
|---|---|---|---|
| R01 | G03 - Bunyi beep berulang saat dinyalakan | K01 - RAM bermasalah | 0.8 |
| R02 | G04 - Sering muncul blue screen (BSOD) | K01 - RAM bermasalah | 0.6 |
| R03 | G02 - Lampu indikator menyala tetapi layar tidak menampilkan apa pun | K01 - RAM bermasalah | 0.5 |
| R04 | G05 - Restart/mati sendiri secara tiba-tiba | K01 - RAM bermasalah | 0.4 |
| R05 | G08 - Performa sangat lambat/lemot | K01 - RAM bermasalah | 0.3 |
| R06 | G09 - Booting/membuka file sangat lama atau terdengar bunyi klik dari hard disk | K02 - Hard disk/SSD bermasalah | 0.8 |
| R07 | G10 - Muncul pesan "No bootable device" / "Operating system not found" | K02 - Hard disk/SSD bermasalah | 0.8 |
| R08 | G04 - Sering muncul blue screen (BSOD) | K02 - Hard disk/SSD bermasalah | 0.4 |
| R09 | G08 - Performa sangat lambat/lemot | K02 - Hard disk/SSD bermasalah | 0.4 |
| R10 | G18 - Windows gagal booting / terjebak loop perbaikan otomatis | K02 - Hard disk/SSD bermasalah | 0.4 |
| R11 | G06 - Bodi laptop terasa sangat panas | K03 - Overheating (kipas/pasta termal) | 0.8 |
| R12 | G07 - Kipas berisik atau berputar kencang terus-menerus | K03 - Overheating (kipas/pasta termal) | 0.7 |
| R13 | G05 - Restart/mati sendiri secara tiba-tiba | K03 - Overheating (kipas/pasta termal) | 0.6 |
| R14 | G08 - Performa sangat lambat/lemot | K03 - Overheating (kipas/pasta termal) | 0.4 |
| R15 | G11 - Baterai cepat habis | K04 - Baterai drop/rusak | 0.8 |
| R16 | G12 - Laptop hanya hidup saat charger tersambung | K04 - Baterai drop/rusak | 0.7 |
| R17 | G05 - Restart/mati sendiri secara tiba-tiba | K04 - Baterai drop/rusak | 0.3 |
| R18 | G13 - Indikator charging tidak menyala / baterai tidak terisi | K05 - Charger/adaptor/port DC rusak | 0.8 |
| R19 | G01 - Laptop tidak menyala sama sekali (tanpa lampu indikator) | K05 - Charger/adaptor/port DC rusak | 0.5 |
| R20 | G12 - Laptop hanya hidup saat charger tersambung | K05 - Charger/adaptor/port DC rusak | 0.4 |
| R21 | G14 - Layar bergaris, berkedip, atau muncul artefak | K06 - VGA/GPU bermasalah | 0.8 |
| R22 | G04 - Sering muncul blue screen (BSOD) | K06 - VGA/GPU bermasalah | 0.4 |
| R23 | G02 - Lampu indikator menyala tetapi layar tidak menampilkan apa pun | K06 - VGA/GPU bermasalah | 0.4 |
| R24 | G06 - Bodi laptop terasa sangat panas | K06 - VGA/GPU bermasalah | 0.3 |
| R25 | G16 - Layar berkedip atau mati saat engsel digerakkan | K07 - Layar LCD/kabel fleksibel rusak | 0.9 |
| R26 | G15 - Layar gelap, tetapi masih terlihat bayangan samar | K07 - Layar LCD/kabel fleksibel rusak | 0.8 |
| R27 | G14 - Layar bergaris, berkedip, atau muncul artefak | K07 - Layar LCD/kabel fleksibel rusak | 0.5 |
| R28 | G02 - Lampu indikator menyala tetapi layar tidak menampilkan apa pun | K07 - Layar LCD/kabel fleksibel rusak | 0.3 |
| R29 | G01 - Laptop tidak menyala sama sekali (tanpa lampu indikator) | K08 - Motherboard bermasalah | 0.5 |
| R30 | G02 - Lampu indikator menyala tetapi layar tidak menampilkan apa pun | K08 - Motherboard bermasalah | 0.4 |
| R31 | G05 - Restart/mati sendiri secara tiba-tiba | K08 - Motherboard bermasalah | 0.3 |
| R32 | G13 - Indikator charging tidak menyala / baterai tidak terisi | K08 - Motherboard bermasalah | 0.3 |
| R33 | G03 - Bunyi beep berulang saat dinyalakan | K08 - Motherboard bermasalah | 0.2 |
| R34 | G18 - Windows gagal booting / terjebak loop perbaikan otomatis | K09 - Sistem operasi corrupt | 0.8 |
| R35 | G04 - Sering muncul blue screen (BSOD) | K09 - Sistem operasi corrupt | 0.5 |
| R36 | G08 - Performa sangat lambat/lemot | K09 - Sistem operasi corrupt | 0.3 |
| R37 | G17 - Muncul iklan/popup tidak wajar atau program asing | K10 - Malware/virus | 0.9 |
| R38 | G08 - Performa sangat lambat/lemot | K10 - Malware/virus | 0.5 |
| R39 | G18 - Windows gagal booting / terjebak loop perbaikan otomatis | K10 - Malware/virus | 0.3 |
| R40 | G19 - Sebagian tombol keyboard tidak berfungsi / kursor bergerak sendiri | K11 - Keyboard/touchpad rusak | 0.9 |
| R41 | G20 - Wi-Fi tidak terdeteksi atau sering terputus | K12 - Modul Wi-Fi bermasalah | 0.9 |

**Bebas konflik:** saat dimuat, `validate_knowledge_base()` memeriksa bahwa tidak ada ID aturan ganda, tidak ada pasangan gejala-kerusakan duplikat, semua kode gejala/kerusakan terdaftar, dan CF pakar berada pada rentang (0, 1]. Satu gejala boleh mengarah ke beberapa kerusakan (misalnya G04 Blue screen) dan hal ini sengaja, karena kerusakan yang sama didukung beberapa gejala sehingga CF gabungan menjadi bermakna.

## 4. Metode Inferensi dan Contoh Perhitungan

### 4.1 Forward Chaining

Penalaran *data-driven*: dari fakta (gejala) menuju kesimpulan (kerusakan).

1. **Working memory** diisi gejala yang dipilih pengguna beserta CF-nya (gejala berkeyakinan "Tidak" dibuang).
2. Cari aturan yang premisnya ada di working memory, yaitu aturan **aktif**.
3. **Eksekusi** aturan: hitung CF aturan dan gabungkan ke kerusakan terkait.
4. Ulangi sampai tidak ada aturan baru yang aktif (fungsi `forward_chaining`).
5. Urutkan kerusakan dari CF tertinggi. Jika tidak ada aturan cocok, hasil kosong dan aplikasi menampilkan pesan wajar.

### 4.2 Certainty Factor

Skala keyakinan pengguna:

| Pilihan | CF pengguna |
|---|---|
| Tidak | 0.0 |
| Sedikit yakin | 0.4 |
| Cukup yakin | 0.6 |
| Yakin | 0.8 |
| Sangat yakin | 1.0 |

Rumus:

- **CF aturan** = CF pengguna x CF pakar
- **CF gabungan** (beberapa aturan ke kerusakan yang sama) = `CF_lama + CF_baru x (1 - CF_lama)`

### 4.3 Contoh perhitungan langkah demi langkah

**Input:** G03 Bunyi beep berulang (Sangat yakin = 1.0) dan G04 Blue screen (Yakin = 0.8).

Aturan aktif menuju K01 RAM bermasalah:

1. R01 (G03 -> K01, CF pakar 0.8): CF = 1.0 x 0.8 = **0.80**
2. R02 (G04 -> K01, CF pakar 0.6): CF = 0.8 x 0.6 = **0.48**
3. Gabungan: 0.80 + 0.48 x (1 - 0.80) = 0.80 + 0.096 = **0.896 (89,6%)**

Kerusakan lain yang ikut aktif karena G04 mendapat CF lebih rendah: K09 = 0.8 x 0.5 = 0.40; K02 = 0.8 x 0.4 = 0.32; K06 = 0.8 x 0.4 = 0.32. Kesimpulan teratas: **RAM bermasalah (89,6%)**.

## 5. Fitur Penjelasan (Explanation Facility)

Modul `engine/explanation.py` dan halaman hasil Streamlit menampilkan:

- **Kesimpulan utama** beserta persentase CF dan kategori kepastian (Rendah, Sedang, Tinggi, Sangat tinggi).
- **Peringkat** seluruh kerusakan yang mungkin, dalam tabel dan grafik batang.
- **Aturan yang aktif (fired rules)**: ID aturan, gejala yang terpenuhi, CF pengguna, CF pakar, CF aturan, dan CF gabungan bertahap.
- **Jejak perhitungan** langkah demi langkah dalam bentuk teks.
- **Saran perbaikan** untuk tiga kerusakan teratas.

Contoh keluaran jejak perhitungan (input pada 4.3):

```text
Kesimpulan: RAM bermasalah (89.6%, kepastian sangat tinggi)

Aturan yang aktif (fired rules):
- R01: JIKA G03 (Bunyi beep berulang saat dinyalakan) MAKA RAM bermasalah
    CF aturan = 1.0 x 0.8 = 0.8000
    CF gabungan awal = 0.8000
- R02: JIKA G04 (Sering muncul blue screen (BSOD)) MAKA RAM bermasalah
    CF aturan = 0.8 x 0.6 = 0.4800
    CF gabungan = 0.8000 + 0.4800 x (1 - 0.8000) = 0.8960
```

**Penanganan input dan error:** tidak ada gejala dipilih menghasilkan peringatan, kode gejala/nilai CF tidak valid ditolak dengan `InvalidInputError`, tidak ada aturan cocok menghasilkan pesan wajar, dan file basis pengetahuan rusak/tidak konsisten menghasilkan `KnowledgeBaseError` yang ditampilkan sebagai pesan (tanpa crash).

## 6. Skenario Pengujian

Nilai "hasil yang diharapkan" dihitung manual terlebih dahulu (lihat kolom `hand_calc` di `tests/test_cases.json`), sedangkan "hasil keluaran aplikasi" diperoleh dari menjalankan `python tests/run_tests.py`.

| ID | Skenario | Input (gejala=CF user) | Hasil yang diharapkan | Hasil keluaran aplikasi | Status |
|---|---|---|---|---|---|
| T01 | Gejala khas RAM: beep + blue screen | G03=1.0, G04=0.8 | K01 RAM bermasalah (89.60%) | K01 RAM bermasalah (89.60%) | Sesuai |
| T02 | Layar: berkedip saat engsel + layar gelap bayangan samar | G16=1.0, G15=1.0 | K07 Layar LCD/kabel fleksibel rusak (98.00%) | K07 Layar LCD/kabel fleksibel rusak (98.00%) | Sesuai |
| T03 | Hard disk: booting lama + No bootable device | G09=1.0, G10=1.0 | K02 Hard disk/SSD bermasalah (96.00%) | K02 Hard disk/SSD bermasalah (96.00%) | Sesuai |
| T04 | Satu gejala dengan keyakinan sedang (Wi-Fi, cukup yakin) | G20=0.6 | K12 Modul Wi-Fi bermasalah (54.00%) | K12 Modul Wi-Fi bermasalah (54.00%) | Sesuai |
| T05 | Overheating: panas + kipas berisik + restart sendiri (yakin) | G06=1.0, G07=1.0, G05=0.8 | K03 Overheating (kipas/pasta termal) (96.88%) | K03 Overheating (kipas/pasta termal) (96.88%) | Sesuai |
| T06 | Malware: popup tidak wajar + performa lambat | G17=1.0, G08=0.8 | K10 Malware/virus (94.00%) | K10 Malware/virus (94.00%) | Sesuai |
| T07 | Baterai: cepat habis + hanya hidup dengan charger | G11=1.0, G12=1.0 | K04 Baterai drop/rusak (94.00%) | K04 Baterai drop/rusak (94.00%) | Sesuai |
| T08 | Kasus ambigu: hanya blue screen (satu gejala, banyak kerusakan) | G04=1.0 | K01 RAM bermasalah (60.00%) | K01 RAM bermasalah (60.00%) | Sesuai |
| T09 | Kasus tepi: tidak ada gejala dipilih | (kosong) | Tidak ada hasil, pesan peringatan | Tidak ada hasil, pesan peringatan | Sesuai |
| T10 | Kasus tepi: kode gejala tidak valid | G99=1.0 | Ditolak: input tidak valid | Ditolak: kode gejala tidak dikenal (InvalidInputError) | Sesuai |

Hasil menjalankan `python tests/run_tests.py`: **10/10 skenario sesuai.**

## 7. Keterbatasan

- Nilai CF pakar adalah estimasi penulis dan belum divalidasi teknisi.
- Aturan hanya memakai premis tunggal (satu gejala per aturan) dan CF positif, sehingga belum memodelkan gejala yang saling meniadakan.
- Cakupan terbatas pada 12 jenis kerusakan umum laptop/PC.
