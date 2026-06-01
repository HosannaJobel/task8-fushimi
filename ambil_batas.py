import osmnx as ox
ward = ox.geocode_to_gdf("Fushimi-ku, Kyoto, Japan")
ward.to_crs(32653).to_file("fushimi_utm.geojson", driver="GeoJSON")
print("OK, fushimi_utm.geojson dibuat")