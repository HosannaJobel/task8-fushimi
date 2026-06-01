"""
siapkan_data_web.py
-------------------
Mengubah data analisis buffer (Fushimi-ku) menjadi file ringan untuk web (Leaflet).
Jalankan di environment yang sama dengan analisis GeoPandas:

    conda activate gis
    python siapkan_data_web.py

Output ada di folder ./data :
    stats.json       -> angka untuk kartu statistik, pie chart, tabel radius
    buffer.geojson   -> zona buffer (hasil dissolve)
    batas.geojson    -> batas ward Fushimi-ku
    rs.geojson       -> titik rumah sakit
    bangunan.geojson -> titik (centroid) bangunan, properti d = 1 (dalam) / 0 (luar)

CATATAN PENTING soal kejujuran data:
    Statistik (stats.json) dihitung dari SELURUH bangunan (akurat).
    Untuk peta, titik bangunan ditampilkan sebagai SAMPEL (default maks. 8.000 per kelas)
    supaya peta tetap ringan & cepat di browser. Ini hanya soal tampilan, bukan perhitungan.
    Naikkan MAKS_TITIK_PER_KELAS bila ingin lebih banyak titik (peta jadi lebih berat).
"""

import json
import pandas as pd
import geopandas as gpd

# ============================ PENGATURAN ============================
CRS_METER = 32653              # Kyoto = UTM 53N
RADIUS_FINAL = 800             # meter (radius yang kamu pilih)
RADII_UJI = [500, 800, 1000, 1500]
MAKS_TITIK_PER_KELAS = 8000    # batas titik yang DITAMPILKAN per kelas (dalam/luar)
SIMPLIFY_M = 8                 # penyederhanaan garis poligon (meter) agar file kecil

# Nama file sumber — sesuaikan dengan punyamu.
# Skrip akan mencoba beberapa nama umum secara otomatis.
KANDIDAT_RS    = ["rumah_sakit.geojson", "rs_utm.geojson", "rs_utm.gpkg"]
KANDIDAT_BNG   = ["bangunan.geojson", "bangunan_utm.geojson", "bangunan_utm.gpkg"]
KANDIDAT_BATAS = ["fushimi_utm.geojson", "fushimi.geojson", "fushimi_utm.gpkg"]
# ===================================================================

import os

def baca_pertama_ada(kandidat, wajib=True):
    for nama in kandidat:
        if os.path.exists(nama):
            print(f"  memakai: {nama}")
            return gpd.read_file(nama)
    if wajib:
        raise FileNotFoundError(
            f"Tidak menemukan satu pun dari: {kandidat}\n"
            f"Letakkan file di folder ini, atau ubah daftar KANDIDAT_* di atas."
        )
    return None

def bulatkan_koordinat(gdf, ndigits=5):
    """Bulatkan koordinat agar GeoJSON jauh lebih kecil."""
    return gdf.set_geometry(
        gdf.geometry.apply(lambda g: g if g is None else _round_geom(g, ndigits))
    )

def _round_geom(geom, n):
    from shapely.ops import transform
    return transform(lambda x, y, z=None: (round(x, n), round(y, n)), geom)

print("1) Membaca data...")
rs    = baca_pertama_ada(KANDIDAT_RS).to_crs(CRS_METER)
bng   = baca_pertama_ada(KANDIDAT_BNG).to_crs(CRS_METER)
batas = baca_pertama_ada(KANDIDAT_BATAS, wajib=False)
if batas is not None:
    batas = batas.to_crs(CRS_METER)

total = len(bng)
print(f"   rumah sakit : {len(rs)}")
print(f"   bangunan    : {total}")

# Fungsi: zona buffer (dissolve) untuk radius tertentu
def zona_buffer(radius):
    buf = rs.geometry.buffer(radius)
    try:
        return buf.union_all()
    except AttributeError:
        return buf.unary_union

print("2) Menghitung statistik semua radius...")
radius_uji = []
for r in RADII_UJI:
    z = zona_buffer(r)
    dalam = int(bng.geometry.intersects(z).sum())
    persen = round(dalam / total * 100, 1) if total else 0
    radius_uji.append({"radius": r, "dalam": dalam,
                       "luar": total - dalam, "persen": persen})
    print(f"   {r:>5} m -> {dalam} ({persen}%)")

# Analisis final
zona = zona_buffer(RADIUS_FINAL)
mask_dalam = bng.geometry.intersects(zona)
dalam = int(mask_dalam.sum())
luar = total - dalam
persen = round(dalam / total * 100, 1) if total else 0

print("3) Menyiapkan file GeoJSON (reproyeksi ke WGS84)...")
os.makedirs("data", exist_ok=True)   # buat folder output bila belum ada

# Buffer zona -> simplify -> 4326
zona_gdf = gpd.GeoDataFrame(geometry=[zona], crs=CRS_METER)
zona_gdf["geometry"] = zona_gdf.geometry.simplify(SIMPLIFY_M)
bulatkan_koordinat(zona_gdf.to_crs(4326)).to_file("data/buffer.geojson", driver="GeoJSON")

# Batas ward
if batas is not None:
    batas2 = batas.copy()
    batas2["geometry"] = batas2.geometry.simplify(SIMPLIFY_M)
    bulatkan_koordinat(batas2.to_crs(4326)).to_file("data/batas.geojson", driver="GeoJSON")

# Rumah sakit (titik)
rs_pt = rs.copy()
rs_pt["geometry"] = rs_pt.geometry.centroid  # jaga-jaga bila ada poligon RS
keep = [c for c in ["name", "amenity"] if c in rs_pt.columns]
rs_pt = rs_pt[keep + ["geometry"]] if keep else rs_pt[["geometry"]]
bulatkan_koordinat(rs_pt.to_crs(4326)).to_file("data/rs.geojson", driver="GeoJSON")

# Bangunan -> centroid + label dalam/luar, lalu SAMPEL untuk tampilan
print("4) Membuat titik bangunan (sampel untuk tampilan)...")
cen = gpd.GeoDataFrame({"d": mask_dalam.astype(int).values},
                       geometry=bng.geometry.centroid, crs=CRS_METER)

def sampel(df, n):
    return df.sample(n=n, random_state=42) if len(df) > n else df

dalam_pts = sampel(cen[cen["d"] == 1], MAKS_TITIK_PER_KELAS)
luar_pts  = sampel(cen[cen["d"] == 0], MAKS_TITIK_PER_KELAS)
tampil = gpd.GeoDataFrame(pd.concat([dalam_pts, luar_pts]), crs=CRS_METER)
bulatkan_koordinat(tampil.to_crs(4326)).to_file("data/bangunan.geojson", driver="GeoJSON")

# stats.json
stats = {
    "wilayah": "Fushimi-ku, Kyoto",
    "crs": f"EPSG:{CRS_METER}",
    "radius_final": RADIUS_FINAL,
    "jumlah_rs": len(rs),
    "total": total,
    "dalam": dalam,
    "luar": luar,
    "persen": persen,
    "radius_uji": radius_uji,
    "titik_ditampilkan": int(len(tampil)),
    "catatan_sampel": (
        f"Statistik dihitung dari seluruh {total} bangunan. "
        f"Peta menampilkan sampel maks. {MAKS_TITIK_PER_KELAS} titik per kelas agar ringan."
    ),
}
with open("data/stats.json", "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

print("\nSELESAI. File ada di folder ./data :")
for nm in ["stats.json", "buffer.geojson", "batas.geojson", "rs.geojson", "bangunan.geojson"]:
    p = os.path.join("data", nm)
    if os.path.exists(p):
        kb = os.path.getsize(p) / 1024
        print(f"   {nm:<18} {kb:8.1f} KB")
print(f"\nRingkasan: {dalam}/{total} bangunan terjangkau ({persen}%) pada radius {RADIUS_FINAL} m.")
