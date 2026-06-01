<div align="center">

# 🏥 Analisis Buffer Jangkauan Rumah Sakit

### Fushimi-ku, Kota Kyoto, Jepang

Dashboard peta interaktif yang menampilkan jangkauan layanan rumah sakit terhadap bangunan di Fushimi-ku menggunakan analisis *buffer*.
Dibuat untuk **Task 8 — Buffer Analysis II**, mata kuliah Kapita Selekta Sistem Informasi (GIS).

<br />

![Leaflet](https://img.shields.io/badge/Leaflet-1.9.4-199900?logo=leaflet&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-4.4-FF6384?logo=chartdotjs&logoColor=white)
![GeoPandas](https://img.shields.io/badge/GeoPandas-Python-139C5A?logo=python&logoColor=white)
![Vercel](https://img.shields.io/badge/Deploy-Vercel-000000?logo=vercel&logoColor=white)
![CRS](https://img.shields.io/badge/CRS-EPSG%3A32653-2F7D52)

**[🔗 Buka Dashboard Langsung »](https://task8-fushimi.vercel.app)**

<br />

<img src="preview.png" alt="Pratinjau peta jangkauan rumah sakit di Fushimi-ku" width="700" />

</div>

---

## ✨ Fitur

- 🗺️ **Peta interaktif** — zoom, pan, dan klik titik rumah sakit untuk melihat info.
- 🎛️ **Kontrol layer** — nyalakan/matikan zona buffer, bangunan, rumah sakit, dan batas ward.
- 🌍 **Pilihan basemap** — OpenStreetMap, citra satelit, abu-abu terang & gelap (Esri).
- 🟢 **Klasifikasi warna** — bangunan **dalam** (hijau) vs **luar** (abu-abu) jangkauan.
- 📊 **Statistik visual** — komposisi terjangkau (diagram lingkaran) & perbandingan radius.

---

## 📊 Hasil Analisis

Pada **radius 800 m** dari **31 rumah sakit**, dari total **84.446 bangunan**:

| Indikator | Nilai |
| :--- | :--- |
| Bangunan terjangkau | **60.935 (72,2%)** |
| Bangunan di luar jangkauan | 23.511 (27,8%) |

**Perbandingan beberapa radius:**

| Radius | Bangunan terjangkau | Persentase |
| ---: | ---: | ---: |
| 500 m | 34.083 | 40,4% |
| **800 m** ✅ | **60.899** | **72,1%** |
| 1.000 m | 72.526 | 85,9% |
| 1.500 m | 81.399 | 96,4% |

> Radius **800 m** dipilih karena berada dalam rentang ideal **40–80%**, memberikan kontras paling informatif antara area terlayani dan kurang terlayani (≈ 10 menit jalan kaki).

---

## 🧰 Teknologi

| Bagian | Tools |
| :--- | :--- |
| Analisis spasial | QGIS, PyQGIS, GeoPandas, Shapely |
| Pengambilan data | OpenStreetMap (osmnx, QuickOSM) |
| Peta web | Leaflet |
| Grafik | Chart.js |
| Hosting | GitHub + Vercel |

---

## 🚀 Menjalankan Secara Lokal

**1. Siapkan data web (dari hasil analisis)**

```bash
conda activate gis
python siapkan_data_web.py
```

Skrip mengisi folder `data/` dengan file ringan: `stats.json`, `buffer.geojson`, `batas.geojson`, `rs.geojson`, dan `bangunan.geojson`.

**2. Jalankan server lokal**

```bash
python -m http.server 8000
```

Buka **http://localhost:8000** di browser.

> ⚠️ Gunakan server lokal (bukan klik dua kali file `index.html`) karena peta memuat data lewat `fetch`.

**3. Publish (otomatis)**

Repo ini terhubung ke Vercel — setiap `git push` ke `main` akan memperbarui situs secara otomatis.

---

## 📁 Struktur Proyek

```text
.
├─ index.html             # Dashboard peta interaktif
├─ siapkan_data_web.py    # Ubah data analisis menjadi file web ringan
├─ vercel.json            # Konfigurasi hosting statis
├─ preview.png            # Gambar pratinjau (untuk README)
└─ data/                  # Data ringan untuk peta
   ├─ stats.json
   ├─ buffer.geojson
   ├─ batas.geojson
   ├─ rs.geojson
   └─ bangunan.geojson
```

> Statistik dihitung dari **seluruh** bangunan; titik pada peta ditampilkan sebagai **sampel** agar ringan di browser.

---

## 🗂️ Sumber Data

Seluruh data spasial (batas ward, rumah sakit, dan bangunan) berasal dari **OpenStreetMap**, diakses melalui **osmnx** dan **QuickOSM**. Batas Fushimi-ku diambil via osmnx karena GADM untuk Jepang hanya menyediakan batas hingga tingkat kota dan tidak memecahnya menjadi *ward*.

Sistem referensi koordinat: **EPSG:32653 (WGS 84 / UTM zone 53N)**.

---

## 👤 Penulis

**Hosanna Jobel** — 1242002046

Kapita Selekta Sistem Informasi (GIS) · Dosen: Zakiul Fahmi Jailani, S.Kom, M.Sc

---

<div align="center">
<sub>Data © OpenStreetMap contributors · Dibuat dengan Leaflet & Chart.js</sub>
</div>
