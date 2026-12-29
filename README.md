# Dashboard Harga Pangan Eceran Antarprovinsi (WFP Indonesia)

Aplikasi visualisasi interaktif berbasis Streamlit dan Plotly untuk tugas akhir mata kuliah Visualisasi Data Lanjut (CAK7AGB4), Program Studi Magister Informatika, Telkom University.

- Penyusun: Chrisman Pardamean Hutagalung (NIM 203012520022)
- Pengguna sasaran: Kepala Badan Pangan Nasional
- Keputusan yang didukung: penentuan provinsi dan pasar prioritas untuk stabilisasi harga beras, penyaluran stok cadangan beras Bulog, serta operasi pasar bulanan
- Batas layanan: aplikasi ini hanya menyajikan pemantauan harga eceran historis dan tidak menetapkan harga pasar, HET, ataupun kuota impor secara otomatis

## Sumber Data

- Portal: Humanitarian Data Exchange (HDX) / World Food Programme (WFP)
- Nama dataset: `Indonesia - Food Prices`
- Halaman dataset resmi: https://data.humdata.org/dataset/wfp-food-prices-for-indonesia
- Tautan unduh langsung CSV harga pangan: https://data.humdata.org/dataset/72cc0659-142b-41af-821a-cb981a852617/resource/2c0e732c-1d93-4366-8f19-0397064ac5d7/download/wfp_food_prices_idn.csv
- Tautan unduh langsung metadata pasar: https://data.humdata.org/dataset/72cc0659-142b-41af-821a-cb981a852617/resource/9d52640e-1fa7-4546-912b-819cb3ace91b/download/wfp_markets_idn.csv
- Cakupan: 347.002 baris, 16 kolom, 34 provinsi, 223 pasar, 30 komoditas, rilis bulanan setiap tanggal 15 (2007 hingga November 2026)
- Tanggal unduh: 27 Desember 2026

## Lima Pertanyaan Uji (T1-T5)

| No | Jenis | Pertanyaan | Panel |
|---|---|---|---|
| T1 | Ikhtisar | Provinsi mana yang rata-rata harga Beras Medium paling tinggi terhadap rata-rata nasional pada bulan acuan (bawaan: November 2026)? | P1 |
| T2 | Perbandingan | Apakah rata-rata harga Beras Medium di Provinsi X lebih tinggi daripada rata-rata nasional, dan berapa persen selisihnya? | P1 -> P2 |
| T3 | Tren | Provinsi mana yang mengalami persentase kenaikan tahunan (YoY) terbesar dibanding bulan yang sama tahun lalu, dan berapa persen? | P2 |
| T4 | Hubungan | Apakah provinsi dengan rata-rata harga Beras Medium lebih tinggi cenderung memiliki volatilitas bulanan (CV%) lebih besar? | P3 |
| T5 | Rincian | Pasar mana saja di Provinsi X yang mencatat harga di atas rata-rata nasional pada bulan acuan, dan berapa harga tiap pasarnya? | P1/P3 -> P4 |

## Struktur Repositori

```text
.
├── .streamlit/
│   └── config.toml          # Konfigurasi tema tampilan
├── app.py                   # Aplikasi utama Streamlit (4 panel P1-P4 + interaksi terkoordinasi)
├── data/
│   └── wfp_clean.csv.gz     # Dataset WFP terkompresi (~2,3 MB, muat ulang < 1 detik)
├── scripts/
│   └── prepare_data.py      # Skrip pengunduh dan pembersih ulang data dari HDX
├── requirements.txt         # Daftar pustaka Python
└── README.md
```

## Menjalankan Aplikasi

```bash
pip install -r requirements.txt
streamlit run app.py
```

Untuk mengunduh dan membersihkan ulang dataset langsung dari portal HDX:

```bash
python3 scripts/prepare_data.py --download
```
# Pantau-Pangan-Nasional
# Pantau-Pangan-Nasional
# Pantau-Pangan-Nasional
