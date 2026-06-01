import geopandas as gpd
import pandas as pd

# ===================== PENGATURAN =====================
CRS_METER = 32653          # Kyoto = UTM 53N (materi pakai 32748 utk Jakarta)
FILE_RS   = "rumah_sakit.geojson"   # ganti ke "rs_utm.geojson" bila itu yg kamu punya
FILE_BNG  = "bangunan.geojson"      # ganti ke "bangunan_utm.geojson" bila perlu
RADIUS_FINAL = 800         # meter — radius yang kamu pilih untuk output akhir
RADII_UJI = [500, 800, 1000, 1500]  # untuk tabel uji (Bagian C)
# ======================================================

# 1. Baca data & samakan CRS ke meter
rs  = gpd.read_file(FILE_RS).to_crs(CRS_METER)
bng = gpd.read_file(FILE_BNG).to_crs(CRS_METER)

print(f"Jumlah rumah sakit : {len(rs)}")
print(f"Total bangunan     : {len(bng)}")
print(f"CRS                : EPSG:{rs.crs.to_epsg()}\n")

# Fungsi bantu: hitung bangunan dalam buffer untuk satu radius
def hitung(radius):
    buf = rs.geometry.buffer(radius)
    try:
        zona = buf.union_all()       # GeoPandas versi baru
    except AttributeError:
        zona = buf.unary_union       # versi lama
    dalam = bng[bng.geometry.intersects(zona)]
    return zona, dalam

# 2. UJI BEBERAPA RADIUS  → tabel untuk justifikasi radius
print("=== Uji Radius ===")
baris = []
total = len(bng)
for r in RADII_UJI:
    _, dalam = hitung(r)
    persen = len(dalam) / total * 100 if total else 0
    baris.append({"radius_m": r, "dalam": len(dalam),
                  "luar": total - len(dalam), "persen": round(persen, 1)})
    print(f"  {r:>5} m → {len(dalam):>5} bangunan ({persen:5.1f}%)")

tabel = pd.DataFrame(baris)
tabel.to_csv("uji_radius.csv", index=False)
print("→ tabel disimpan: uji_radius.csv\n")

# 3. ANALISIS FINAL (radius pilihan) → simpan subset bangunan
zona_final, bng_dalam = hitung(RADIUS_FINAL)
dalam = len(bng_dalam)
persen = dalam / total * 100 if total else 0

print("=== Hasil Final ===")
print(f"Radius final       : {RADIUS_FINAL} m")
print(f"Dalam buffer       : {dalam}")
print(f"Luar buffer        : {total - dalam}")
print(f"Persen terjangkau  : {persen:.1f}%")

# 4. Simpan output
bng_dalam.to_file("bangunan_dalam_buffer.geojson", driver="GeoJSON")
gpd.GeoDataFrame(geometry=[zona_final], crs=CRS_METER) \
   .to_file("buffer_zona.geojson", driver="GeoJSON")
print("→ disimpan: bangunan_dalam_buffer.geojson, buffer_zona.geojson")