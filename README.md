# Dashboard Analisis Buffer — Fushimi-ku, Kyoto

Peta interaktif untuk Task 8 (Buffer Analysis II): jangkauan rumah sakit terhadap
bangunan di Fushimi-ku. Dibuat dengan **Leaflet** (peta) + **Chart.js** (statistik),
disajikan sebagai situs statis yang bisa di-publish gratis di **Vercel**.

Fitur (sesuai slide "Kreativitas Visual & Analitis di Python"):
- Peta interaktif: zoom, pan, klik rumah sakit.
- Layer on/off: buffer, bangunan, batas ward, rumah sakit.
- Klasifikasi warna: bangunan **dalam** (hijau) vs **luar** (abu-abu) buffer.
- Komposisi (pie) terjangkau vs tidak.
- Perbandingan beberapa radius (grafik batang + tabel).

---

## 1. Siapkan data (sekali, di komputermu)

Letakkan file hasil OSM/analisis di folder yang sama dengan `siapkan_data_web.py`.
Skrip otomatis mencari nama umum (`rumah_sakit.geojson` / `rs_utm.geojson`,
`bangunan.geojson` / `bangunan_utm.geojson`, `fushimi_utm.geojson`). Lalu:

```bash
conda activate gis
python siapkan_data_web.py
```

Skrip mengisi folder `data/` dengan: `stats.json`, `buffer.geojson`, `batas.geojson`,
`rs.geojson`, `bangunan.geojson`.

> Atur `RADIUS_FINAL`, `RADII_UJI`, dan `MAKS_TITIK_PER_KELAS` di bagian atas skrip
> bila perlu. Statistik selalu dihitung dari **seluruh** bangunan; titik di peta
> ditampilkan sebagai **sampel** agar ringan di browser.

## 2. Tes di komputer (opsional tapi disarankan)

Buka lewat server lokal (bukan klik dua kali — `fetch` butuh http):

```bash
python -m http.server 8000
# buka http://localhost:8000 di browser
```

## 3. Simpan ke GitHub

```bash
git init
git add .
git commit -m "Dashboard buffer Fushimi-ku"
git branch -M main
git remote add origin https://github.com/USERNAME/task8-fushimi.git
git push -u origin main
```

(Buat repo kosong dulu di github.com, lalu salin URL-nya ke perintah di atas.)

## 4. Publish ke Vercel

1. Masuk ke https://vercel.com → login dengan akun GitHub.
2. **Add New… → Project** → pilih repo `task8-fushimi` → **Import**.
3. Framework Preset: **Other**. Build & Output Settings dibiarkan kosong
   (ini situs statis, tidak perlu build). Root Directory: `./`.
4. **Deploy**. Setelah selesai, kamu dapat URL publik
   (mis. `https://task8-fushimi.vercel.app`) — itu yang dimasukkan ke slide.

Setiap kali kamu `git push`, Vercel otomatis memperbarui situs.

---

## Struktur file

```
task8-web/
├─ index.html              # dashboard (sudah jadi)
├─ siapkan_data_web.py     # ubah data analisis -> file web ringan
├─ vercel.json             # konfigurasi statis (opsional)
├─ README.md
└─ data/
   ├─ stats.json           # angka (contoh ada; ditimpa skrip)
   ├─ buffer.geojson       # dihasilkan skrip
   ├─ batas.geojson        # dihasilkan skrip
   ├─ rs.geojson           # dihasilkan skrip
   └─ bangunan.geojson     # dihasilkan skrip
```

## Masalah umum

| Gejala | Sebab | Solusi |
|--------|-------|--------|
| Peta kosong, charts tampil | file `data/*.geojson` belum dibuat | jalankan `siapkan_data_web.py` |
| Buka file langsung → data tak muncul | `fetch` butuh http | pakai `python -m http.server` atau Vercel |
| Peta lambat / berat | terlalu banyak titik | turunkan `MAKS_TITIK_PER_KELAS` |
| Kartu "Rumah sakit" tampil "—" | `jumlah_rs` belum diisi | normal sebelum skrip; terisi otomatis setelah dijalankan |
