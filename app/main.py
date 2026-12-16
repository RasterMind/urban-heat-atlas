import sys
from pathlib import Path
import html

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
import geopandas as gpd
import folium
from streamlit_folium import st_folium
import pandas as pd
import numpy as np
import plotly.express as px
from branca.colormap import LinearColormap
from data_loader import load_roads

st.set_page_config(page_title="Urban Heat Atlas", page_icon="🌍", layout="wide")

st.markdown("""
<style>
:root {
  --uha-charcoal:#202B32;
  --uha-slate:#394B50;
  --uha-copper:#B8794B;
  --uha-sand:#D7B28A;
  --uha-bg:#F1EEE9;
  --uha-paper:#FFFFFF;
  --uha-muted:#68747A;
  --uha-line:#E2DDD5;
}
.stApp { background:var(--uha-bg); color:var(--uha-charcoal); }
.block-container { max-width:1900px; padding-top:.45rem; padding-bottom:1.2rem; }
[data-testid="stHeader"] { background:rgba(241,238,233,.94); }
[data-testid="stToolbar"] { right:1rem; }
.hero {
  background:linear-gradient(112deg,#202B32 0%,#303F43 68%,#394B50 100%);
  padding:.95rem 1.35rem; border-radius:12px; color:#fff; margin:0 0 .75rem;
  box-shadow:0 12px 28px rgba(32,43,50,.13); position:relative; overflow:hidden;
  border-bottom:4px solid var(--uha-copper);
}
section[data-testid="stSidebar"] { position:relative; overflow:hidden; }
section[data-testid="stSidebar"] [data-testid="stRadio"] { position:relative; z-index:2; }

.hero h1 { color:#fff; margin:0; font-size:1.55rem; font-weight:760; letter-spacing:.055em; }
.hero p { color:#D8D1C8; margin:.48rem 0 0; font-size:.94rem; }
.eyebrow,.uha-kicker { color:var(--uha-sand); font-size:.69rem; font-weight:760; letter-spacing:.15em; text-transform:uppercase; margin-bottom:.42rem; }
section[data-testid="stSidebar"] { background:var(--uha-charcoal); border-right:1px solid #465258; min-width:150px; width:150px !important; }
section[data-testid="stSidebar"] * { color:#F1EEE9; }
.sidebar-brand { padding:13px 10px 18px; margin:0 0 14px; border-bottom:1px solid rgba(215,178,138,.24); }
.sidebar-brand-mark { color:#FFFFFF; font-size:1.02rem; font-weight:850; letter-spacing:.05em; line-height:1.05; }
.sidebar-brand-sub { color:#D7B28A; font-size:.68rem; font-weight:760; letter-spacing:.16em; margin-top:4px; }
section[data-testid="stSidebar"] [data-testid="stRadio"] > label { display:none; }
section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] { gap:5px; }
section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label {
  background:transparent; border-radius:8px; padding:7px 8px; margin:0; border:1px solid transparent;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label > div:first-child { display:none; }
section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label p { font-size:.78rem; font-weight:650; white-space:nowrap; }
section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
  background:#B8794B; border-color:#D7B28A;
}
section[data-testid="stSidebar"] [data-baseweb="tag"] * { color:var(--uha-charcoal); }
section[data-testid="stSidebar"] [data-baseweb="select"] > div { background:#394B50; border-color:#59676B; border-radius:9px; }
section[data-testid="stSidebar"] [data-testid="stMarkdown"] a { color:#D7B28A; }
h1,h2,h3 { color:var(--uha-charcoal); letter-spacing:-.025em; }
h2 { font-size:1.28rem !important; font-weight:740 !important; }
h3 { font-size:1.04rem !important; font-weight:710 !important; }
[data-testid="stMetric"] { background:#fff; border:1px solid var(--uha-line); border-top:3px solid var(--uha-copper); border-radius:13px; padding:15px 17px; box-shadow:0 4px 13px rgba(32,43,50,.045); }
[data-testid="stMetricLabel"] { color:var(--uha-muted); font-size:.79rem; font-weight:620; }
[data-testid="stMetricValue"] { color:var(--uha-charcoal); font-weight:760; }
[data-testid="stMetricDelta"] { color:var(--uha-copper); }
[data-testid="stSelectbox"] label,[data-testid="stMultiSelect"] label,[data-testid="stTextInput"] label { color:#48565B; font-weight:660; }
[data-testid="stSelectbox"] [data-baseweb="select"] > div,[data-testid="stTextInput"] input { border-radius:9px; border-color:#D5CEC4; background:#fff; }
[data-testid="stDataFrame"] { border:1px solid var(--uha-line); border-radius:11px; overflow:hidden; }
.stButton button,.stDownloadButton button { border-radius:9px; font-weight:680; border:1px solid var(--uha-copper); }
.stButton button[kind="primary"],.stDownloadButton button { background:var(--uha-charcoal); color:#fff; }
.stButton button[kind="primary"]:hover,.stDownloadButton button:hover { background:var(--uha-copper); border-color:var(--uha-copper); color:#fff; }
hr { border-color:#DDD6CC; }
.uha-section { background:#fff; border:1px solid var(--uha-line); border-left:4px solid var(--uha-copper); border-radius:12px; padding:14px 17px; margin:0 0 12px; box-shadow:0 3px 12px rgba(32,43,50,.035); }
.uha-note { color:var(--uha-muted); font-size:.82rem; }
div[data-testid="stPlotlyChart"] { background:#fff; border:1px solid var(--uha-line); border-radius:12px; padding:5px; }
[data-testid="stExpander"] { background:#fff; border:1px solid var(--uha-line); border-radius:11px; }

/* Birleşik KPI bandı */
.kpi-band { display:grid; grid-template-columns:1.35fr repeat(4,1fr); align-items:stretch;
  background:linear-gradient(105deg,#fff 0%,#fbf8f3 100%); border:1px solid #D8B28C;
  border-radius:15px; overflow:hidden; margin:12px 0 17px; box-shadow:0 5px 16px rgba(32,43,50,.055); }
.kpi-band-title { background:linear-gradient(130deg,#B8794B 0%,#9D6036 100%); color:#fff;
  display:flex; align-items:center; gap:12px; padding:16px 19px; font-weight:760; font-size:.98rem; line-height:1.25; }
.kpi-band-item { display:flex; align-items:center; gap:12px; padding:14px 17px; min-width:0; position:relative; }
.kpi-band-item + .kpi-band-item:before { content:""; position:absolute; left:0; top:20%; bottom:20%; width:1px; background:#DECBB7; }
.kpi-band-icon { color:#B8794B; font-size:1.75rem; line-height:1; flex:0 0 auto; font-weight:800; min-width:28px; text-align:center; }
.kpi-band-label { color:#68747A; font-size:.74rem; font-weight:650; white-space:nowrap; }
.kpi-band-value { color:#202B32; font-size:1.55rem; font-weight:820; line-height:1.2; margin-top:2px; white-space:nowrap; }
.kpi-band-unit { color:#68747A; font-size:.7rem; margin-top:1px; }
.street-empty-state { min-height:310px; display:flex; flex-direction:column; align-items:center; justify-content:center;
  text-align:center; padding:26px 20px; background:linear-gradient(145deg,#fff 0%,#F8F5F0 100%);
  border:1px solid #E2DDD5; border-radius:13px; }
.street-empty-icon { width:58px; height:58px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  background:#F3E6D9; color:#B8794B; font-size:1.65rem; margin-bottom:13px; }
.street-empty-title { color:#202B32; font-size:1.05rem; font-weight:780; margin-bottom:6px; }
.street-empty-copy { color:#68747A; font-size:.78rem; line-height:1.55; max-width:270px; }
@media (max-width:1100px) { .kpi-band { grid-template-columns:repeat(2,1fr); } .kpi-band-title { grid-column:1/-1; } }
@media (max-width:650px) { .kpi-band { grid-template-columns:1fr 1fr; } .kpi-band-item { padding:11px; } .kpi-band-value { font-size:1.25rem; } }
.street-detail-card { background:#fff; border:1px solid var(--uha-line); border-radius:13px;
  padding:13px 14px; margin:0 0 12px; box-shadow:0 3px 12px rgba(32,43,50,.045); }
.street-detail-head { background:linear-gradient(112deg,#202B32 0%,#394B50 100%);
  border-bottom:3px solid #B8794B; border-radius:10px; padding:13px 14px; color:#fff; margin-bottom:11px; }
.street-detail-head .name { font-size:1.02rem; font-weight:750; line-height:1.3; margin:3px 0 5px; }
.street-detail-head .meta { color:#D8D1C8; font-size:.73rem; }
.street-detail-kicker { color:#B8794B; font-size:.66rem; font-weight:760; letter-spacing:.13em;
  text-transform:uppercase; margin:0 0 7px; }
.street-detail-grid { display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-bottom:11px; }
.street-detail-stat { background:#F5F2ED; border:1px solid #E8E1D8; border-radius:9px; padding:9px 10px; }
.street-detail-stat .label { color:#68747A; font-size:.7rem; }
.street-detail-stat .value { color:#202B32; font-size:1.12rem; font-weight:760; margin-top:2px; }
.street-detail-row { display:flex; justify-content:space-between; gap:10px; padding:6px 0;
  border-bottom:1px solid #EEEAE4; font-size:.78rem; line-height:1.25; }
.street-detail-row:last-child { border-bottom:0; }
.street-detail-row .key { color:#68747A; }
.street-detail-row .val { color:#202B32; font-weight:650; text-align:right; }
.uha-nav-note { color:#68747A; font-size:.78rem; margin-top:-.45rem; margin-bottom:.75rem; }
.uha-page-title { display:flex; align-items:center; gap:10px; margin:0 0 12px; }
.uha-page-title span { color:#B8794B; font-size:.7rem; font-weight:760; letter-spacing:.15em; text-transform:uppercase; }
.top-filter-panel { background:#fff; border:1px solid var(--uha-line); border-radius:10px; padding:8px 12px 2px; margin:0 0 9px; }
.street-select-label {
  min-height:42px; height:42px; display:flex; align-items:center; gap:9px;
  padding:0 13px; border:1px solid #E2DDD5; border-radius:10px;
  background:linear-gradient(90deg,#F7E7D7,#FFFFFF); color:#394B50;
  font-size:.82rem; font-weight:750; letter-spacing:.02em;
}
.street-select-label .pin { color:#B8794B; font-size:1.2rem; }
.bottom-filter-wrap { margin-top:10px; padding:8px 10px; background:#FFFFFF;
  border:1px solid #E2DDD5; border-radius:12px; box-shadow:0 3px 12px rgba(32,43,50,.06); }
.bottom-filter-wrap [data-testid="stPopover"] button {
  border:1px solid #B8794B !important; color:#202B32 !important;
  background:#FFF9F2 !important; border-radius:9px !important; font-weight:700 !important;
}

div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stMetric"]) { gap:.55rem; }

</style>
<div class="hero"><div class="eyebrow">Spatial intelligence · İzmir</div><h1>URBAN HEAT ATLAS</h1><p>Street-Level Urban Heat Island Mapping Platform &nbsp;·&nbsp; Konak, İzmir</p></div>
""", unsafe_allow_html=True)

# Sol dikey gezinme: referans görseldeki sabit navigasyon rayı.
if "main_view" not in st.session_state:
    st.session_state["main_view"] = "Harita"

st.sidebar.markdown(
    '<div class="sidebar-brand"><div class="sidebar-brand-mark">URBAN</div>'
    '<div class="sidebar-brand-sub">HEAT ATLAS</div></div>',
    unsafe_allow_html=True,
)
main_view = st.sidebar.radio(
    "Ana bölüm",
    ["Harita", "Analiz", "Veri kataloğu", "Ayarlar"],
    format_func=lambda value: {
        "Harita": "🗺  Harita",
        "Analiz": "▥  Analiz",
        "Veri kataloğu": "▤  Veri Kataloğu",
        "Ayarlar": "⚙  Ayarlar",
    }.get(value, value),
    key="main_view",
    label_visibility="collapsed",
)
if main_view != "Harita":
    st.session_state["show_street_analysis"] = False

if main_view == "Ayarlar":
    st.markdown('<div class="uha-kicker">UYGULAMA AYARLARI</div>', unsafe_allow_html=True)
    st.subheader("Görünüm ve filtre ayarları")
    st.info("Harita filtreleri haritanın altındaki Harita Filtreleri düğmesinden açılır. Proje alanı sınırı ve KIA sınıf renkleri kaynak veriden korunur.")
    st.caption("Uygulama, mevcut QGIS analiz sonuçlarını görüntüler; yeni tahmin veya gelecek senaryosu üretmez.")

@st.cache_data(show_spinner="Coğrafi veriler yükleniyor...")
def get_data():
    return load_roads()

try:
    source_gdf, roads = get_data()
except Exception as exc:
    st.error(f"Veri yüklenemedi: {exc}")
    st.info("data/YOL_.gpkg dosyasının proje klasöründe bulunduğunu kontrol edin.")
    st.stop()

@st.cache_data(show_spinner="Proje alanı sınırı yükleniyor...")
def get_project_boundary():
    boundary_path = ROOT / "data" / "Proje_Sinir.gpkg"
    if not boundary_path.exists():
        return None
    boundary_gdf = gpd.read_file(boundary_path, layer="calismaalani")
    # Dosyanın CRS metadatası tanımsız; koordinat kapsamı YOL_.gpkg (EPSG:5253)
    # ile örtüştüğü için kaynak CRS bu şekilde tanımlanıp web haritasına dönüştürülür.
    boundary_gdf = boundary_gdf.set_crs("EPSG:5253", allow_override=True)
    return boundary_gdf.to_crs(epsg=4326)

try:
    project_boundary = get_project_boundary()
except Exception as exc:
    project_boundary = None
    st.warning(f"Proje alanı sınırı yüklenemedi: {exc}")

# Haritada gösterilebilecek değişkenler: görünen ad -> veri sütunu
VARIABLE_GROUPS = {
    "Temel veriler": {
        "Sıcaklık (°C) (Ort)": "temperature",
        "Yol Malzemesi": "road_material",
        "Trafik Yoğunluğu": "traffic",
        "Ulaşım Altyapısı": "transport",
        "Kaldırım Durumu": "sidewalk",
        "Yol Genişliği (Şerit Sayısı)": "road_width",
        "Üst Örtü Varlığı": "cover",
        "Ağaç Gölgesi Varlığı": "tree_shade",
    },
    "Puanlama analizleri": {
        "Puanlama - Sıcaklık Ort.": "score_temperature",
        "Puanlama - Yol Malzemesi": "score_material",
        "Puanlama - Trafik Yoğunluğu": "score_traffic",
        "Puanlama - Yol Genişliği": "score_width",
        "Puanlama - Gölge / Yeşil": "score_green",
        "Puanlama - Üst Örtü": "score_cover",
        "Puanlama - Ulaşım Türü": "score_transport",
        "Puanlama - Toplam Puan": "total_score",
    },
    "KIA senaryosu": {
        "Puanlama - KIA Senaryosu": "kia_class",
    },
}

# Filtreler harita bölümünün altında açılır; değerler session_state üzerinden okunur.
classes = sorted(roads["kia_class"].dropna().astype(str).unique()) if "kia_class" in roads else []
materials = sorted(roads["road_material"].dropna().astype(str).unique()) if "road_material" in roads else []
if main_view == "Harita":
    selected_classes = st.session_state.get("map_kia_filter", classes)
    selected_materials = st.session_state.get("map_material_filter", materials)
else:
    selected_classes = classes
    selected_materials = materials

filtered = roads.copy()
if selected_classes and "kia_class" in filtered:
    filtered = filtered[filtered["kia_class"].isin(selected_classes)]
elif not selected_classes and "kia_class" in filtered:
    filtered = filtered.iloc[0:0]
if selected_materials and "road_material" in filtered:
    filtered = filtered[filtered["road_material"].isin(selected_materials)]
elif not selected_materials and "road_material" in filtered:
    filtered = filtered.iloc[0:0]

# Harita katmanı seçimi yalnızca harita ekranında gösterilir.
if main_view == "Harita":
    st.markdown('<div class="uha-kicker">HARİTA KATMANI SEÇİMİ</div>', unsafe_allow_html=True)
    selector_col1, selector_col2 = st.columns([1, 2], gap="small")
    with selector_col1:
        selected_group = st.selectbox("Değişken grubu", list(VARIABLE_GROUPS.keys()), index=0)
    with selector_col2:
        variable_options = VARIABLE_GROUPS[selected_group]
        selected_label = st.selectbox("Haritada görselleştirilecek değişken", list(variable_options.keys()))
else:
    selected_group = list(VARIABLE_GROUPS.keys())[0]
    variable_options = VARIABLE_GROUPS[selected_group]
    selected_label = list(variable_options.keys())[0]
selected_variable = variable_options[selected_label]

if selected_variable not in filtered.columns:
    st.error(f"Seçilen değişken veri setinde bulunamadı: {selected_variable}")
    st.stop()

# Haritadan veya listeden seçilen sokak session_state içinde korunur.
if "_pending_map_osm_id" in st.session_state and not filtered.empty:
    _pending_id = str(st.session_state.pop("_pending_map_osm_id"))
    _pending_match = filtered.index[filtered["osm_id"].astype(str) == _pending_id] if "osm_id" in filtered else []
    if len(_pending_match):
        st.session_state["street_detail_selector_v11"] = _pending_match[0]

if not filtered.empty:
    _detail_source = filtered.copy()
    _detail_source["_street_label"] = _detail_source["name"].fillna("İsimsiz sokak").astype(str) if "name" in _detail_source else "Sokak"
    if "osm_id" in _detail_source:
        _detail_source["_street_label"] += " · OSM " + _detail_source["osm_id"].astype(str)
    _detail_indices = _detail_source.index.tolist()
    _selector_key = "street_detail_selector_v11"
    if _selector_key not in st.session_state:
        st.session_state[_selector_key] = None
    if st.session_state[_selector_key] not in _detail_indices and st.session_state[_selector_key] is not None:
        st.session_state[_selector_key] = None
    if main_view == "Harita":
        _street_label_col, _street_select_col = st.columns([1.15, 6.85], gap="small")
        with _street_label_col:
            st.markdown(
                '<div class="street-select-label"><span class="pin">⌖</span><span>SOKAK SEÇİMİ</span></div>',
                unsafe_allow_html=True,
            )
        with _street_select_col:
            selected_detail_index = st.selectbox(
                "Sokak seçimi", options=_detail_indices,
                index=None,
                placeholder="Sokak seçiniz veya haritadan bir yol seçin...",
                format_func=lambda idx: _detail_source.loc[idx, "_street_label"],
                key=_selector_key, label_visibility="collapsed"
            )
    else:
        selected_detail_index = st.session_state.get(_selector_key)
    selected_row = _detail_source.loc[selected_detail_index] if selected_detail_index is not None else None
    selected_osm_id = str(selected_row["osm_id"]) if selected_row is not None and "osm_id" in selected_row else None
else:
    _detail_source = filtered.copy()
    selected_detail_index = None
    selected_row = None
    selected_osm_id = None

# Değişken türünü belirle. Sayısal kolonlar sürekli renk skalasıyla,
# metinsel kolonlar kategori bazlı renklerle gösterilir.
KIA_COLORS = {
    "Çok olumsuz KIA": "#b2182b",
    "Olumsuz KIA": "#ef8a62",
    "Orta düzey KIA": "#fddc7a",
    "Olumlu KIA": "#67a9cf",
    "Çok olumlu KIA": "#1a9850",
}
NUMERIC_COLORS = ["#2c7bb6", "#abd9e9", "#ffffbf", "#fdae61", "#d7191c"]
CATEGORY_COLORS = [
    "#2b83ba", "#abdda4", "#fdae61", "#d7191c", "#8073ac",
    "#66c2a5", "#e6ab02", "#a6761d", "#1b9e77", "#7570b3",
]

values = filtered[selected_variable]
numeric_values = pd.to_numeric(values, errors="coerce")
is_numeric = pd.api.types.is_numeric_dtype(values) or (
    numeric_values.notna().sum() > 0 and numeric_values.notna().sum() == values.notna().sum()
)

legend_items = []
numeric_bins = None
color_map = {}

if selected_variable == "kia_class":
    color_map = KIA_COLORS.copy()
    legend_items = [(k, v) for k, v in KIA_COLORS.items() if k in values.dropna().astype(str).unique()]
    is_numeric = False
elif is_numeric and numeric_values.notna().any():
    # Sınıf sınırlarını filtrelenmiş veri yerine tüm veri setinden üret.
    # Böylece filtreler değiştiğinde aynı değer aynı renkte kalır.
    reference_values = pd.to_numeric(roads[selected_variable], errors="coerce").dropna()
    valid = reference_values if not reference_values.empty else numeric_values.dropna()
    try:
        _, bin_edges = pd.qcut(
            valid, q=min(5, valid.nunique()), duplicates="drop", retbins=True
        )
        bin_edges = np.unique(bin_edges.astype(float))
        if len(bin_edges) >= 2:
            numeric_bins = bin_edges
            for i in range(len(bin_edges) - 1):
                legend_items.append((
                    f"{bin_edges[i]:.2f} – {bin_edges[i + 1]:.2f}",
                    NUMERIC_COLORS[min(i, 4)]
                ))
    except (ValueError, IndexError):
        numeric_bins = None
    if numeric_bins is None or len(legend_items) == 0:
        vmin, vmax = float(valid.min()), float(valid.max())
        numeric_bins = np.array([vmin, vmax]) if vmin != vmax else None
        legend_items = [(f"{vmin:.2f} – {vmax:.2f}", NUMERIC_COLORS[2])]
else:
    normalized = values.fillna("Veri yok").astype(str).str.strip()
    unique_values = sorted(normalized.unique(), key=str.casefold)
    for i, value in enumerate(unique_values):
        color = "#9ca3af" if value in {"-", "Veri yok", "", "nan"} else CATEGORY_COLORS[i % len(CATEGORY_COLORS)]
        color_map[value] = color
        legend_items.append((value, color))

def get_feature_color(value):
    if selected_variable == "kia_class":
        return KIA_COLORS.get(str(value).strip(), "#9ca3af")
    if is_numeric:
        try:
            val = float(value)
        except (TypeError, ValueError):
            return "#9ca3af"
        if numeric_bins is not None and len(numeric_bins) >= 2:
            idx = int(np.searchsorted(numeric_bins[1:-1], val, side="right"))
            return NUMERIC_COLORS[min(idx, 4)]
        return NUMERIC_COLORS[2]
    return color_map.get(str(value).strip(), "#9ca3af")

if main_view == "Harita" and not st.session_state.get("show_street_analysis", False):
    _avg_temp = f"{filtered['temperature'].mean():.2f}" if "temperature" in filtered and filtered["temperature"].notna().any() else "—"
    _avg_score = f"{filtered['total_score'].mean():.2f}" if "total_score" in filtered and filtered["total_score"].notna().any() else "—"
    _kpi_html = f'''<div class="kpi-band">
      <div class="kpi-band-title"><svg viewBox="0 0 48 48" aria-hidden="true" style="width:34px;height:34px;display:block;stroke:#B8794B;fill:none;stroke-width:3;stroke-linecap:round;stroke-linejoin:round"><path d="M24 5c-2 8-10 11-10 21a10 10 0 0 0 20 0C34 16 26 13 24 5z"/><path d="M24 25c-3 3-4 5-4 8a4 4 0 0 0 8 0c0-3-1-5-4-8z"/></svg><span>Kentsel Isı Adası<br>Göstergeleri</span></div>
      <div class="kpi-band-item"><div class="kpi-band-icon"><svg viewBox="0 0 48 48" aria-hidden="true" style="width:34px;height:34px;display:block;stroke:#B8794B;fill:none;stroke-width:3;stroke-linecap:round;stroke-linejoin:round"><path d="M4 42 17 6M44 42 31 6M24 8v7m0 7v7m0 7v6"/></svg></div><div><div class="kpi-band-label">Gösterilen yol</div><div class="kpi-band-value">{len(filtered):,}</div><div class="kpi-band-unit">Sokak</div></div></div>
      <div class="kpi-band-item"><div class="kpi-band-icon"><svg viewBox="0 0 48 48" aria-hidden="true" style="width:34px;height:34px;display:block;stroke:#B8794B;fill:none;stroke-width:3;stroke-linecap:round;stroke-linejoin:round"><ellipse cx="24" cy="10" rx="16" ry="6"/><path d="M8 10v27c0 4 7 7 16 7s16-3 16-7V10M8 23c0 4 7 7 16 7s16-3 16-7"/></svg></div><div><div class="kpi-band-label">Veri kaydı</div><div class="kpi-band-value">{len(roads):,}</div><div class="kpi-band-unit">Kayıt</div></div></div>
      <div class="kpi-band-item"><div class="kpi-band-icon"><svg viewBox="0 0 48 48" aria-hidden="true" style="width:34px;height:34px;display:block;stroke:#B8794B;fill:none;stroke-width:3;stroke-linecap:round;stroke-linejoin:round"><path d="M19 28V9a5 5 0 0 1 10 0v19a11 11 0 1 1-10 0z"/><path d="M24 16v19"/></svg></div><div><div class="kpi-band-label">Ort. sıcaklık</div><div class="kpi-band-value">{_avg_temp} °C</div></div></div>
      <div class="kpi-band-item"><div class="kpi-band-icon"><svg viewBox="0 0 48 48" aria-hidden="true" style="width:34px;height:34px;display:block;stroke:#B8794B;fill:none;stroke-width:3;stroke-linecap:round;stroke-linejoin:round"><path d="M8 40V26h8v14zM21 40V16h8v24zM34 40V6h8v34z"/></svg></div><div><div class="kpi-band-label">Ort. KIA puanı</div><div class="kpi-band-value">{_avg_score}</div></div></div>
    </div>'''
    st.markdown(_kpi_html, unsafe_allow_html=True)


if main_view == "Analiz":
    st.caption("Genel portföy göstergeleri · Filtreler sol panelden uygulanır.")
    st.markdown('<div class="uha-kicker">ANALİTİK GÖRÜNÜM</div>', unsafe_allow_html=True)
    st.subheader("Kentsel ısı adası göstergeleri")
    chart_cols = st.columns(4, gap="medium")

    with chart_cols[0]:
        st.markdown('<div class="uha-section"><b>Değişken dağılımı</b></div>', unsafe_allow_html=True)
        if "temperature" in filtered.columns and filtered["temperature"].notna().any():
            _temp_data = pd.DataFrame({"temperature": pd.to_numeric(filtered["temperature"], errors="coerce").dropna()})
            _fig = px.histogram(_temp_data, x="temperature", nbins=10,
                                labels={"temperature": "Sıcaklık (°C)", "count": "Sokak sayısı"},
                                color_discrete_sequence=["#B8794B"])
            _fig.update_layout(height=270, margin=dict(l=8,r=8,t=12,b=8), showlegend=False,
                               paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                               font_color="#394B50")
            st.plotly_chart(_fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Sıcaklık verisi bulunmuyor.")

    with chart_cols[1]:
        st.markdown('<div class="uha-section"><b>KIA senaryosu dağılımı</b></div>', unsafe_allow_html=True)
        if "kia_class" in filtered.columns and filtered["kia_class"].notna().any():
            _kia_data = filtered["kia_class"].fillna("Veri yok").value_counts().rename_axis("KIA senaryosu").reset_index(name="Sokak sayısı")
            _kia_palette = {"Çok olumsuz KIA":"#b2182b", "Olumsuz KIA":"#ef8a62",
                            "Orta düzey KIA":"#fddc7a", "Olumlu KIA":"#67a9cf",
                            "Çok olumlu KIA":"#1a9850"}
            _fig = px.pie(_kia_data, names="KIA senaryosu", values="Sokak sayısı",
                          color="KIA senaryosu", color_discrete_map=_kia_palette, hole=.52)
            _fig.update_layout(height=270, margin=dict(l=5,r=5,t=12,b=5),
                               paper_bgcolor="#FFFFFF", font_color="#394B50",
                               legend=dict(font=dict(size=9)))
            st.plotly_chart(_fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("KIA sınıfı verisi bulunmuyor.")

    with chart_cols[2]:
        st.markdown('<div class="uha-section"><b>Yol malzemesi dağılımı</b></div>', unsafe_allow_html=True)
        if "road_material" in filtered.columns and filtered["road_material"].notna().any():
            _material_data = filtered["road_material"].fillna("Veri yok").value_counts().rename_axis("Yol malzemesi").reset_index(name="Sokak sayısı")
            _fig = px.bar(_material_data, x="Sokak sayısı", y="Yol malzemesi", orientation="h",
                          color_discrete_sequence=["#B8794B"])
            _fig.update_layout(height=270, margin=dict(l=5,r=8,t=12,b=8),
                               yaxis={"categoryorder":"total ascending"},
                               paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                               font_color="#394B50", showlegend=False)
            st.plotly_chart(_fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Yol malzemesi verisi bulunmuyor.")

    with chart_cols[3]:
        st.markdown('<div class="uha-section"><b>Sıcaklık – KIA ilişkisi</b></div>', unsafe_allow_html=True)
        if {"temperature", "kia_class"}.issubset(filtered.columns):
            _rel = filtered[["temperature", "kia_class"]].copy()
            _rel["temperature"] = pd.to_numeric(_rel["temperature"], errors="coerce")
            _rel = _rel.dropna()
            if not _rel.empty:
                _fig = px.box(_rel, x="kia_class", y="temperature", color="kia_class",
                              color_discrete_map={"Çok olumsuz KIA":"#b2182b", "Olumsuz KIA":"#ef8a62",
                                                  "Orta düzey KIA":"#fddc7a", "Olumlu KIA":"#67a9cf",
                                                  "Çok olumlu KIA":"#1a9850"})
                _fig.update_layout(height=270, margin=dict(l=5,r=5,t=12,b=8),
                                   showlegend=False, xaxis_title="KIA senaryosu",
                                   yaxis_title="Sıcaklık (°C)", paper_bgcolor="#FFFFFF",
                                   plot_bgcolor="#FFFFFF", font_color="#394B50")
                st.plotly_chart(_fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.info("İlişki grafiği için yeterli veri bulunmuyor.")
        else:
            st.info("Sıcaklık veya KIA sınıfı değişkeni bulunmuyor.")


if main_view == "Harita" and not st.session_state.get("show_street_analysis", False):
    left, right = st.columns([2.25, 1], gap="medium")
    with left:
        st.markdown(f'<div class="uha-kicker">MEKÂNSAL GÖRÜNÜM · {html.escape(selected_label)}</div>', unsafe_allow_html=True)
        if filtered.empty:
            st.warning("Seçilen filtrelerde gösterilecek yol bulunamadı.")
        else:
            center = filtered.geometry.union_all().centroid
            fmap = folium.Map(
                location=[center.y, center.x],
                zoom_start=15,
                tiles="OpenStreetMap",
                control_scale=True,
            )

            # Tarayıcının tıklanan SVG/GeoJSON yoluna eklediği siyah focus
            # dikdörtgenini kaldırır; tooltip ve popup etkileşimleri korunur.
            focus_style = """
            <style>
            .leaflet-container .leaflet-interactive:focus,
            .leaflet-container path.leaflet-interactive:focus,
            .leaflet-container svg path:focus {
                outline: none !important;
                filter: none;
            }
            </style>
            """
            fmap.get_root().html.add_child(folium.Element(focus_style))

            def style_fn(feature):
                value = feature["properties"].get(selected_variable)
                props = feature.get("properties", {})
                is_selected = selected_osm_id is not None and str(props.get("osm_id")) == selected_osm_id
                return {
                    "color": get_feature_color(value),
                    "weight": 5,
                    "opacity": 0.92,
                }

            tooltip_fields = list(dict.fromkeys([
                c for c in ["name", selected_variable, "kia_class", "temperature", "total_score", "road_material"]
                if c in filtered.columns
            ]))
            aliases = {
                "name": "Sokak",
                "kia_class": "KIA senaryosu",
                "temperature": "Sıcaklık (°C)",
                "total_score": "Toplam puan",
                "road_material": "Yol malzemesi",
            }
            popup_fields = [c for c in [
                "osm_id", "name", "temperature", "road_material", "traffic", "transport",
                "sidewalk", "road_width", "cover", "tree_shade", "score_temperature",
                "score_material", "score_traffic", "score_width", "score_green",
                "score_cover", "score_transport", "total_score", "kia_class"
            ] if c in filtered.columns]
            popup_aliases = {
                "osm_id": "OSM ID", "name": "Sokak adı", "temperature": "Sıcaklık (°C)",
                "road_material": "Yol malzemesi", "traffic": "Trafik yoğunluğu",
                "transport": "Ulaşım altyapısı", "sidewalk": "Kaldırım durumu",
                "road_width": "Yol genişliği", "cover": "Üst örtü",
                "tree_shade": "Ağaç gölgesi", "score_temperature": "Puanlama - Sıcaklık",
                "score_material": "Puanlama - Yol malzemesi", "score_traffic": "Puanlama - Trafik",
                "score_width": "Puanlama - Yol genişliği", "score_green": "Puanlama - Gölge / Yeşil",
                "score_cover": "Puanlama - Üst örtü", "score_transport": "Puanlama - Ulaşım",
                "total_score": "Toplam puan", "kia_class": "KIA senaryosu",
            }

            # Proje sınırı: önce çizilir, etkileşimsiz tutulur; böylece altındaki sokakların
            # tooltip/popup etkileşimlerini engellemez.
            if project_boundary is not None and not project_boundary.empty:
                folium.GeoJson(
                    project_boundary.to_json(),
                    name="Proje alanı sınırı",
                    overlay=True,
                    control=True,
                    show=True,
                    interactive=False,
                    style_function=lambda feature: {
                        "color": "#B8794B",
                        "weight": 2.5,
                        "opacity": 0.95,
                        "dashArray": "7 6",
                        "fill": False,
                        "fillOpacity": 0,
                    },
                ).add_to(fmap)

            def style_fn(feature):
                value = feature["properties"].get(selected_variable)
                return {
                    "color": get_feature_color(value),
                    "weight": 5,
                    "opacity": 0.92,
                    "lineCap": "round",
                    "lineJoin": "round",
                    "fill": False,
                    "fillOpacity": 0,
                }

            tooltip_fields = list(dict.fromkeys([
                c for c in ["name", selected_variable, "kia_class", "temperature", "total_score", "road_material"]
                if c in filtered.columns
            ]))
            aliases = {
                "name": "Sokak",
                "kia_class": "KIA senaryosu",
                "temperature": "Sıcaklık (°C)",
                "total_score": "Toplam puan",
                "road_material": "Yol malzemesi",
            }
            popup_fields = [c for c in [
                "osm_id", "name", "temperature", "road_material", "traffic", "transport",
                "sidewalk", "road_width", "cover", "tree_shade", "score_temperature",
                "score_material", "score_traffic", "score_width", "score_green",
                "score_cover", "score_transport", "total_score", "kia_class"
            ] if c in filtered.columns]
            popup_aliases = {
                "osm_id": "OSM ID", "name": "Sokak adı", "temperature": "Sıcaklık (°C)",
                "road_material": "Yol malzemesi", "traffic": "Trafik yoğunluğu",
                "transport": "Ulaşım altyapısı", "sidewalk": "Kaldırım durumu",
                "road_width": "Yol genişliği", "cover": "Üst örtü",
                "tree_shade": "Ağaç gölgesi", "score_temperature": "Puanlama - Sıcaklık",
                "score_material": "Puanlama - Yol malzemesi", "score_traffic": "Puanlama - Trafik",
                "score_width": "Puanlama - Yol genişliği", "score_green": "Puanlama - Gölge / Yeşil",
                "score_cover": "Puanlama - Üst örtü", "score_transport": "Puanlama - Ulaşım",
                "total_score": "Toplam puan", "kia_class": "KIA senaryosu",
            }

            folium.GeoJson(
                filtered.to_json(),
                name=selected_label,
                style_function=style_fn,
                tooltip=folium.GeoJsonTooltip(
                    fields=tooltip_fields,
                    aliases=[aliases.get(c, popup_aliases.get(c, c)) for c in tooltip_fields],
                    sticky=True,
                ),
            ).add_to(fmap)

            # Harita görünümünü hem yolları hem proje poligonunu kapsayacak şekilde ayarla.
            if project_boundary is not None and not project_boundary.empty:
                map_bounds = project_boundary.total_bounds
                fmap.fit_bounds([[map_bounds[1], map_bounds[0]], [map_bounds[3], map_bounds[2]]],
                                padding=(24, 24), max_zoom=16)

            # Seçili sokak vurguları etkileşimsizdir; mouse olayları alttaki yol katmanına gider.
            # fill=False ayarı çizgisel yol geometrisinin poligon/kare gibi doldurulmasını önler.
            if selected_detail_index is not None and selected_osm_id is not None:
                selected_feature = filtered[
                    filtered["osm_id"].astype(str) == selected_osm_id
                ]
                if not selected_feature.empty:
                    selected_geojson = selected_feature.to_json()
                    folium.GeoJson(
                        selected_geojson,
                        name="Seçili sokak parıltısı",
                        interactive=False,
                        style_function=lambda feature: {
                            "color": "#B8794B", "weight": 13, "opacity": 0.25,
                            "lineCap": "round", "lineJoin": "round",
                            "fill": False, "fillOpacity": 0,
                        },
                    ).add_to(fmap)
                    folium.GeoJson(
                        selected_geojson,
                        name="Seçili sokak açık konturu",
                        interactive=False,
                        style_function=lambda feature: {
                            "color": "#F1EEE9", "weight": 7, "opacity": 1.0,
                            "lineCap": "round", "lineJoin": "round",
                            "fill": False, "fillOpacity": 0,
                        },
                    ).add_to(fmap)
                    folium.GeoJson(
                        selected_geojson,
                        name="Seçili sokak",
                        interactive=False,
                        style_function=lambda feature: {
                            "color": "#B8794B", "weight": 3.5, "opacity": 1.0,
                            "lineCap": "round", "lineJoin": "round",
                            "fill": False, "fillOpacity": 0,
                        },
                    ).add_to(fmap)

            # Dinamik lejant
            legend_rows = "".join(
                f"<div style='display:flex;align-items:center;gap:7px;margin:4px 0;'>"
                f"<span style='display:inline-block;width:13px;height:13px;background:{color};border:1px solid #777;border-radius:2px;'></span>"
                f"<span>{html.escape(str(label))}</span></div>"
                for label, color in legend_items
            )
            legend_method = "Sınıf sınırları tüm veri setine göre sabittir." if is_numeric else "Kategoriler sabit renklerle gösterilir."
            boundary_legend = (
                "<div style='display:flex;align-items:center;gap:7px;margin:7px 0 4px;'>"
                "<span style='display:inline-block;width:18px;border-top:3px dashed #B8794B;'></span>"
                "<span>Proje alanı sınırı</span></div>"
                if project_boundary is not None else ""
            )
            legend_html = f"""
            <div style='position:fixed;bottom:24px;right:24px;z-index:9999;
                        background:rgba(255,255,255,.97);padding:13px 15px;
                        border:1px solid #94a3b8;border-radius:9px;
                        box-shadow:0 3px 12px rgba(15,23,42,.22);
                        font-family:Arial,sans-serif;font-size:12px;max-width:285px;
                        max-height:42vh;overflow-y:auto;'>
                <div style='font-weight:700;font-size:13px;margin-bottom:8px;'>{html.escape(selected_label)}</div>
                {legend_rows}
                {boundary_legend}
                <div style='color:#475569;font-size:10px;line-height:1.35;margin-top:8px;border-top:1px solid #e2e8f0;padding-top:7px;'>
                    {legend_method}<br>Gösterilen yol: {len(filtered)}
                </div>
            </div>
            """
            fmap.get_root().html.add_child(folium.Element(legend_html))
            folium.LayerControl(collapsed=True).add_to(fmap)
            map_state = st_folium(
                fmap, use_container_width=True, height=590,
                returned_objects=["last_clicked", "last_object_clicked"],
                key="uha_interactive_map_v11"
            )

            # Haritaya tıklanan koordinata en yakın yol geometrisini bul.
            # Mesafe hesabı metre bazında EPSG:5253 üzerinde yapılır.
            _clicked = None
            if isinstance(map_state, dict):
                _clicked = map_state.get("last_clicked") or map_state.get("last_object_clicked")
            if _clicked and "lat" in _clicked and "lng" in _clicked:
                _click_signature = (round(float(_clicked["lat"]), 6), round(float(_clicked["lng"]), 6))
                if st.session_state.get("_last_handled_map_click") != _click_signature:
                    try:
                        from shapely.geometry import Point
                        _click_point = gpd.GeoSeries(
                            [Point(float(_clicked["lng"]), float(_clicked["lat"]))],
                            crs="EPSG:4326"
                        ).to_crs(epsg=5253).iloc[0]
                        _roads_metric = filtered.to_crs(epsg=5253)
                        _distances = _roads_metric.geometry.distance(_click_point)
                        _nearest_idx = _distances.idxmin()
                        _nearest_distance = float(_distances.loc[_nearest_idx])
                        if _nearest_distance <= 45 and "osm_id" in filtered.columns:
                            st.session_state["_pending_map_osm_id"] = str(filtered.loc[_nearest_idx, "osm_id"])
                            st.session_state["_last_handled_map_click"] = _click_signature
                            st.rerun()
                        else:
                            st.session_state["_last_handled_map_click"] = _click_signature
                    except Exception as _map_click_error:
                        st.warning(f"Harita seçimi işlenemedi: {_map_click_error}")

    with right:
        st.markdown('<div class="uha-kicker">Sokak inceleme</div>', unsafe_allow_html=True)
        st.subheader("Sokak seçiniz" if selected_row is None else "Seçili sokak")
        if filtered.empty:
            st.info("Seçilen filtrelerde gösterilecek yol bulunamadı. Filtreleri değiştirebilirsiniz.")
        elif selected_row is None:
            st.markdown(
                '<div class="street-empty-state">'
                '<div class="street-empty-icon">⌖</div>'
                '<div class="street-empty-title">Sokak seçiniz</div>'
                '<div class="street-empty-copy">İncelemek istediğiniz sokağı harita üzerinden seçin veya yukarıdaki sokak listesini kullanın. Seçiminizden sonra sıcaklık, KIA puanı ve yol özellikleri burada gösterilecektir.</div>'
                '</div>', unsafe_allow_html=True
            )
        else:
            _street_name = str(selected_row.get("name", "İsimsiz sokak"))
            _kia = str(selected_row.get("kia_class", "Sınıflandırılmamış"))
            _score = pd.to_numeric(pd.Series([selected_row.get("total_score")]), errors="coerce").iloc[0]
            _temp = pd.to_numeric(pd.Series([selected_row.get("temperature")]), errors="coerce").iloc[0]
            _osm = str(selected_row.get("osm_id", "-"))
            _temp_text = f"{_temp:.2f} °C" if pd.notna(_temp) else "Veri yok"
            _score_text = f"{_score:.0f}" if pd.notna(_score) else "Veri yok"

            st.markdown(
                f'<div class="street-detail-head">'
                f'<div class="uha-kicker">SEÇİLİ SOKAK</div>'
                f'<div class="name">{html.escape(_street_name)}</div>'
                f'<div class="meta">OSM ID: {html.escape(_osm)} &nbsp;·&nbsp; {html.escape(_kia)}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="street-detail-grid">'
                f'<div class="street-detail-stat"><div class="label">Ortalama sıcaklık</div><div class="value">{_temp_text}</div></div>'
                f'<div class="street-detail-stat"><div class="label">Toplam puan</div><div class="value">{_score_text} / 14</div></div>'
                f'</div>',
                unsafe_allow_html=True,
            )

            detail_groups = {
                "YOL ÖZELLİKLERİ": [
                    ("road_material", "Yol malzemesi"), ("traffic", "Trafik yoğunluğu"),
                    ("transport", "Ulaşım altyapısı"), ("sidewalk", "Kaldırım durumu"),
                    ("road_width", "Yol genişliği"), ("cover", "Üst örtü"),
                    ("tree_shade", "Ağaç gölgesi"),
                ],
                "PUANLAMA BİLEŞENLERİ": [
                    ("score_temperature", "Sıcaklık"), ("score_material", "Yol malzemesi"),
                    ("score_traffic", "Trafik"), ("score_width", "Yol genişliği"),
                    ("score_green", "Gölge / yeşil"), ("score_cover", "Üst örtü"),
                    ("score_transport", "Ulaşım"), ("total_score", "Toplam puan"),
                ],
            }
            for group_name, fields in detail_groups.items():
                detail_rows = []
                for col, label in fields:
                    if col in filtered.columns:
                        val = selected_row[col]
                        if pd.isna(val):
                            val = "Veri yok"
                        elif isinstance(val, (float, np.floating)):
                            val = f"{val:.2f}" if not float(val).is_integer() else str(int(val))
                        detail_rows.append(
                            f'<div class="street-detail-row"><span class="key">{html.escape(label)}</span>'
                            f'<span class="val">{html.escape(str(val))}</span></div>'
                        )
                st.markdown(
                    f'<div class="street-detail-card"><div class="street-detail-kicker">{group_name}</div>'
                    f'{"".join(detail_rows)}</div>',
                    unsafe_allow_html=True,
                )

            _one_row = pd.DataFrame([selected_row.drop(labels=["geometry", "_street_label"], errors="ignore")])
            st.download_button(
                "Seçili sokağın verilerini CSV indir",
                _one_row.to_csv(index=False).encode("utf-8-sig"),
                "secili_sokak_detayi.csv",
                "text/csv",
                use_container_width=True,
            )
            if st.button("Detaylı Analiz", type="primary", use_container_width=True):
                st.session_state["show_street_analysis"] = True
                st.rerun()
            st.caption("Sokak seçimi hem haritadaki yol geometrisine tıklayarak hem de üstteki listeden yapılabilir.")




    # Filtre kontrolü harita ve sokak panelinin ALTINDA, sağa hizalıdır.
    filter_spacer, filter_action = st.columns([7, 1.6])
    with filter_action:
        st.markdown('<div class="bottom-filter-wrap">', unsafe_allow_html=True)
        with st.popover("☷  Harita Filtreleri", use_container_width=True):
            st.markdown("**Harita filtreleri**")
            st.multiselect("KIA sınıfı", classes, default=selected_classes, key="map_kia_filter")
            st.multiselect("Yol malzemesi", materials, default=selected_materials, key="map_material_filter")
        st.markdown('</div>', unsafe_allow_html=True)


if main_view == "Harita" and st.session_state.get("show_street_analysis", False):
    st.markdown('<div class="uha-kicker">SOKAK BAZINDA ANALİZ</div>', unsafe_allow_html=True)
    back_col, title_col = st.columns([1, 5])
    with back_col:
        if st.button("← Haritaya dön", use_container_width=True):
            st.session_state["show_street_analysis"] = False
            st.rerun()
    if selected_row is None:
        st.warning("Önce haritadan veya listeden bir sokak seçin.")
    else:
        _detail_name = str(selected_row.get("name", "İsimsiz sokak"))
        st.markdown(f'<div class="street-detail-head"><div class="uha-kicker">SEÇİLİ SOKAK · DETAYLI ANALİZ</div><div class="name">{html.escape(_detail_name)}</div><div class="meta">OSM ID: {html.escape(str(selected_row.get("osm_id", "-")))} · {html.escape(str(selected_row.get("kia_class", "Sınıflandırılmamış")))}</div></div>', unsafe_allow_html=True)
        d1, d2, d3, d4 = st.columns(4)
        _t = pd.to_numeric(pd.Series([selected_row.get("temperature")]), errors="coerce").iloc[0]
        _s = pd.to_numeric(pd.Series([selected_row.get("total_score")]), errors="coerce").iloc[0]
        d1.metric("Sıcaklık", f"{_t:.2f} °C" if pd.notna(_t) else "Veri yok")
        d2.metric("Toplam puan", f"{_s:.0f}" if pd.notna(_s) else "Veri yok")
        d3.metric("KIA senaryosu", str(selected_row.get("kia_class", "Veri yok")))
        d4.metric("Yol malzemesi", str(selected_row.get("road_material", "Veri yok")))

        detail_left, detail_right = st.columns([1.2, 1])
        with detail_left:
            st.markdown('<div class="uha-section"><b>Puanlama bileşenleri</b></div>', unsafe_allow_html=True)
            score_map = {
                "Sıcaklık": "score_temperature", "Yol malzemesi": "score_material",
                "Trafik": "score_traffic", "Yol genişliği": "score_width",
                "Gölge / yeşil": "score_green", "Üst örtü": "score_cover",
                "Ulaşım": "score_transport",
            }
            score_rows = [{"Bileşen": label, "Puan": pd.to_numeric(pd.Series([selected_row.get(col)]), errors="coerce").iloc[0]}
                          for label, col in score_map.items()]
            score_df = pd.DataFrame(score_rows).dropna()
            if not score_df.empty:
                fig = px.bar(score_df, x="Puan", y="Bileşen", orientation="h", text="Puan",
                             color_discrete_sequence=["#B8794B"])
                fig.update_layout(height=330, margin=dict(l=8,r=8,t=10,b=8),
                                  paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                                  font_color="#394B50", showlegend=False,
                                  yaxis={"categoryorder":"total ascending"})
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.info("Bu sokak için puanlama bileşeni bulunmuyor.")
        with detail_right:
            st.markdown('<div class="uha-section"><b>Portföy içindeki sıcaklık konumu</b></div>', unsafe_allow_html=True)
            if "temperature" in roads.columns and pd.notna(_t):
                temp_portfolio = pd.DataFrame({"temperature": pd.to_numeric(roads["temperature"], errors="coerce").dropna()})
                fig = px.histogram(temp_portfolio, x="temperature", nbins=10, labels={"temperature":"Sıcaklık (°C)", "count":"Sokak sayısı"},
                                   color_discrete_sequence=["#D7B28A"])
                fig.add_vline(x=float(_t), line_color="#B2182B", line_width=3,
                              annotation_text="Seçili sokak", annotation_position="top")
                fig.update_layout(height=330, margin=dict(l=8,r=8,t=25,b=8),
                                  paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                                  font_color="#394B50", showlegend=False)
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.info("Sıcaklık karşılaştırması için veri bulunmuyor.")
        st.markdown('<div class="uha-section"><b>Sokağın tüm öznitelikleri</b></div>', unsafe_allow_html=True)
        _detail_table = pd.DataFrame([selected_row.drop(labels=["geometry", "_street_label"], errors="ignore")])
        st.dataframe(_detail_table.T.rename(columns={_detail_table.index[0]: "Değer"}), use_container_width=True)

if main_view == "Veri kataloğu":

    st.divider()
    st.markdown('<div class="uha-kicker">Veri kataloğu</div>', unsafe_allow_html=True)
    st.subheader("Sokak bazında öznitelik tablosu")
    search = st.text_input("Sokak adına göre ara", placeholder="Örn. Mustafa Kemal Sahil Bulvarı")
    table = filtered.copy()
    if search and "name" in table:
        table = table[table["name"].fillna("").str.contains(search, case=False, regex=False)]

    show_cols = [c for c in [
        "osm_id", "name", "temperature", "road_material", "traffic", "transport",
        "sidewalk", "road_width", "cover", "tree_shade", "score_temperature",
        "score_material", "score_traffic", "score_width", "score_green", "score_cover",
        "score_transport", "total_score", "kia_class"
    ] if c in table.columns]
    pretty = {
        "osm_id": "OSM ID", "name": "Sokak adı", "temperature": "Sıcaklık (°C)",
        "road_material": "Yol malzemesi", "traffic": "Trafik yoğunluğu",
        "transport": "Ulaşım altyapısı", "sidewalk": "Kaldırım durumu",
        "road_width": "Yol genişliği", "cover": "Üst örtü", "tree_shade": "Ağaç gölgesi",
        "score_temperature": "Puanlama - Sıcaklık", "score_material": "Puanlama - Yol malzemesi",
        "score_traffic": "Puanlama - Trafik", "score_width": "Puanlama - Yol genişliği",
        "score_green": "Puanlama - Gölge / Yeşil", "score_cover": "Puanlama - Üst örtü",
        "score_transport": "Puanlama - Ulaşım", "total_score": "Toplam puan",
        "kia_class": "KIA senaryosu",
    }
    st.dataframe(table[show_cols].rename(columns=pretty), use_container_width=True, hide_index=True)

    csv = table[show_cols].rename(columns=pretty).to_csv(index=False).encode("utf-8-sig")
    st.download_button("Filtrelenmiş tabloyu CSV indir", csv, "urban_heat_atlas_verileri.csv", "text/csv")

    with st.expander("Proje, veri ve yöntem bilgisi"):
        st.write(f"Kaynak katman: yollar · Kaynak CRS: {source_gdf.crs} · Harita CRS: EPSG:4326")
        st.write("Proje alanı sınırı: Proje_Sinir.gpkg / calismaalani")
        st.write("Bu uygulama mevcut QGIS analiz sonuçlarını görüntüler. Yeni sıcaklık tahmini veya gelecek senaryosu üretmez.")
        st.caption("KIA sınıfları ve puanlar kaynak GeoPackage özniteliklerinden alınır; uygulama bunları yeniden hesaplamaz.")
        st.caption("Sayısal değişkenler beşli kantil sınıflarıyla, kategorik değişkenler ayrı renklerle gösterilir.")

        st.markdown("---")
        st.markdown("**KIA puanlama sistemi**")
        st.write("Kentsel ısı adası koşulları yedi kriter üzerinden değerlendirilir. Her kriter, aşağıdaki kategorik veya sayısal eşiklere göre puanlanır. Yüksek puan daha olumsuz, düşük puan daha olumlu koşulları ifade eder.")

        st.markdown("**1. Termal gösterge – Ortalama sıcaklık**")
        st.table(pd.DataFrame([
            {"Koşul": "≥ 45 °C", "Puan": 3},
            {"Koşul": "40–44,9 °C", "Puan": 2},
            {"Koşul": "35–39,9 °C", "Puan": 1},
            {"Koşul": "< 35 °C", "Puan": 0},
        ]))

        st.markdown("**2. Fiziksel çevre özellikleri**")
        st.table(pd.DataFrame([
            {"Kriter": "Yol malzemesi", "Kategori": "Asfalt", "Puan": 3},
            {"Kriter": "Yol malzemesi", "Kategori": "Parke / koyu taş", "Puan": 2},
            {"Kriter": "Yol malzemesi", "Kategori": "Arnavut kaldırımı", "Puan": 1},
            {"Kriter": "Yol malzemesi", "Kategori": "Toprak / çimen", "Puan": 0},
            {"Kriter": "Yol genişliği", "Kategori": "≥ 4 şerit", "Puan": 3},
            {"Kriter": "Yol genişliği", "Kategori": "3 şerit", "Puan": 2},
            {"Kriter": "Yol genişliği", "Kategori": "2 şerit", "Puan": 1},
            {"Kriter": "Yol genişliği", "Kategori": "Şeritsiz", "Puan": 0},
        ]))

        st.markdown("**3. Ulaşım ve trafik etkisi**")
        st.table(pd.DataFrame([
            {"Kriter": "Trafik yoğunluğu", "Kategori": "Yüksek", "Puan": 3},
            {"Kriter": "Trafik yoğunluğu", "Kategori": "Orta", "Puan": 2},
            {"Kriter": "Trafik yoğunluğu", "Kategori": "Az", "Puan": 1},
            {"Kriter": "Trafik yoğunluğu", "Kategori": "Taşıt yok", "Puan": 0},
            {"Kriter": "Ulaşım türü", "Kategori": "Taşıt ağırlıklı", "Puan": 3},
            {"Kriter": "Ulaşım türü", "Kategori": "Taşıt + yaya", "Puan": 2},
            {"Kriter": "Ulaşım türü", "Kategori": "Bisiklet / tramvay", "Puan": 1},
            {"Kriter": "Ulaşım türü", "Kategori": "Yaya", "Puan": 0},
        ]))

        st.markdown("**4. Yeşil ve gölgelendirme etkisi – Soğutucu faktör**")
        st.table(pd.DataFrame([
            {"Kriter": "Ağaç gölgesi", "Kategori": "Yok", "Puan": 2},
            {"Kriter": "Ağaç gölgesi", "Kategori": "Orta", "Puan": 1},
            {"Kriter": "Ağaç gölgesi", "Kategori": "Var", "Puan": 0},
            {"Kriter": "Üst örtü", "Kategori": "Yok", "Puan": 1},
            {"Kriter": "Üst örtü", "Kategori": "Var", "Puan": 0},
        ]))
        st.caption("Ağaç gölgesi ve üst örtünün varlığı soğutucu etki olarak puanı düşürür.")
        st.write("Yedi kriterin puanları doğrudan toplanır. Kriterlerin teorik toplam puan aralığı 0–18'dir. Termal gösterge ana belirleyici olarak tanımlansa da mevcut toplama yönteminde ayrı bir ağırlık katsayısı uygulanmaz.")

        st.markdown("**Mevcut KIA puan sınıfları**")
        st.table(pd.DataFrame([
            {"Toplam puan": "12 ve üzeri", "KIA sınıfı": "Çok olumsuz KIA"},
            {"Toplam puan": "8–11", "KIA sınıfı": "Olumsuz KIA"},
            {"Toplam puan": "4–7", "KIA sınıfı": "Orta düzey KIA"},
            {"Toplam puan": "0–3", "KIA sınıfı": "Olumlu KIA"},
        ]))
        st.caption("Sınıf eşikleri mevcut haliyle korunmuştur. Bu bölüm puanlama yöntemini açıklar; kaynak GeoPackage'teki puanları veya KIA sınıflarını yeniden hesaplamaz.")


    st.caption("URBAN HEAT ATLAS  ·  CHARCOAL & COPPER EDITION  ·  KONAK / İZMİR")
