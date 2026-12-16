from pathlib import Path
import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GPKG_PATH = ROOT / "data" / "YOL_.gpkg"
LAYER_NAME = "yollar"

# The GeoPackage contains QGIS-joined fields with long prefixes. Resolve them by suffix.
FIELD_SUFFIXES = {
    "temperature": "Sıcaklık (°C) (Ort)",
    "road_material": "Yol Malzemesi",
    "traffic": "Trafik Yoğunluğu",
    "transport": "Ulaşım Altyapısı",
    "sidewalk": "Kaldırım Durumu",
    "road_width": "Yol Genişliği ( Serit Sayısı)",
    "cover": "Üst Örtü Varlığı (Varsa ne olduğu)",
    "tree_shade": "Ağaç Gölgesi Varlığı",
    "score_temperature": "Puanlama - Sıcaklık Ort.",
    "score_material": "Puanlama - Yol Malzemesi",
    "score_traffic": "Puanlama - Trafik Yoğunluğu",
    "score_width": "Puanlama - Yol Genişliği",
    "score_green": "Puanlama - Gölge / Yeşil",
    "score_cover": "Puanlama - Üst Örtü",
    "score_transport": "Puanlama - Ulaşım Türü",
    "total_score": "Puanlama - Toplam Puan",
    "kia_class": "Puanlama - KIA Senaryosu",
}


def load_roads():
    if not GPKG_PATH.exists():
        raise FileNotFoundError(f"GeoPackage bulunamadı: {GPKG_PATH}")
    gdf = gpd.read_file(GPKG_PATH, layer=LAYER_NAME)
    rename = {}
    for short_name, suffix in FIELD_SUFFIXES.items():
        matches = [c for c in gdf.columns if c.endswith(suffix)]
        if matches:
            rename[matches[0]] = short_name
    gdf = gdf.rename(columns=rename)

    # Normalize text values without changing the underlying scoring methodology.
    for col in gdf.select_dtypes(include="object").columns:
        if col != gdf.geometry.name:
            gdf[col] = gdf[col].map(lambda x: x.strip() if isinstance(x, str) else x)
    if "kia_class" in gdf.columns:
        gdf["kia_class"] = gdf["kia_class"].replace({"Olumsuz KIA ": "Olumsuz KIA"})
    if "temperature" in gdf.columns:
        gdf["temperature"] = pd.to_numeric(gdf["temperature"], errors="coerce")
    if "total_score" in gdf.columns:
        gdf["total_score"] = pd.to_numeric(gdf["total_score"], errors="coerce")

    # Web maps use longitude/latitude (WGS84); source data remains untouched.
    if gdf.crs is None:
        raise ValueError("Kaynak katmanda koordinat sistemi tanımlı değil.")
    web_gdf = gdf.to_crs(epsg=4326)
    return gdf, web_gdf
