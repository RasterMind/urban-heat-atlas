# Urban Heat Atlas

### Street-Level Urban Heat Island Mapping Platform

<p align="center">
  <strong>An Interactive WebGIS Platform for Street-Level Urban Heat Analysis</strong>
</p>

<p align="center">
  <a href="https://urban-heat-atlas-qbbltfm75ux66fm8vxahmn.streamlit.app/">Live Demo</a>
  |
  <a href="https://github.com/RasterMind/urban-heat-atlas">GitHub Repository</a>
</p>

![Urban Heat Atlas Dashboard](assets/dashboard.png)
---

## Overview

**Urban Heat Atlas** is an interactive WebGIS platform designed to visualize and explore street-level urban heat island (UHI) analysis results in Konak, Izmir, Türkiye.

Developed using Python and Streamlit, the platform transforms geospatial analysis outputs into an interactive web environment. It enables users to explore street-level environmental characteristics, examine urban heat indicators, and investigate spatial differences across the study area.

The project combines geospatial data processing, spatial visualization, and descriptive analytics within a unified dashboard.

## Key Features

- **Interactive WebGIS:** Explore street-level spatial data on an OpenStreetMap basemap.
- **Street-Level Inspection:** Select individual streets and examine their environmental attributes and scoring components.
- **Dynamic Visualization:** Display different analysis variables through thematic map layers.
- **KIA Classification:** Explore street-level urban heat island assessment categories.
- **Interactive Filtering:** Filter streets according to selected attributes and classifications.
- **Analytical Dashboard:** Explore temperature distributions, classification frequencies, and descriptive statistics.
- **KPI Monitoring:** Review key indicators such as average temperature and average KIA score.
- **Data Catalogue:** Access attribute descriptions and analysis methodology.
- **CSV Export:** Export available data for further analysis.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Web Application | Streamlit |
| Geospatial Processing | GeoPandas, QGIS |
| Data Processing | Pandas, NumPy |
| Interactive Mapping | Folium, Leaflet |
| Visualization | Plotly |
| Spatial Data | GeoPackage |
| Basemap | OpenStreetMap |

## Study Area

**Konak, Izmir, Türkiye**

The platform presents street-level analysis results for 74 road segments within the defined study area.

## Analytical Framework

The spatial assessment considers multiple street-level characteristics:

- Surface temperature
- Road material
- Traffic density
- Road width
- Vegetation and tree shade
- Covered structures
- Transportation infrastructure

These characteristics are represented through individual scoring components and an overall assessment score.

The platform enables users to explore the resulting classifications and understand how different environmental attributes relate to street-level urban heat conditions.

## Project Structure

```text
urban-heat-atlas/
│
├── app/
│   ├── main.py
│   └── data_loader.py
│
├── data/
│   ├── YOL_.gpkg
│   └── Proje_Sinir.gpkg
│
├── README.md
├── requirements.txt
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/RasterMind/urban-heat-atlas.git
cd urban-heat-atlas
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
python -m streamlit run app/main.py
```

The application will be available locally at:

```text
http://localhost:8501
```

## Project Scope and Limitations

Urban Heat Atlas is a spatial visualization and analytical exploration platform.

It presents existing QGIS-based analysis outputs through an interactive web interface. It does not independently generate temperature forecasts, climate projections, or future urban heat scenarios.

The displayed indicators should be interpreted within the scope of the underlying study methodology and available datasets.

## Data and Reproducibility

The project uses geospatial datasets prepared for the study area.

Users intending to reproduce or extend the analysis should review the data sources, coordinate reference systems, attribute definitions, and applicable data redistribution licenses.

## Author

**RasterMind**

Independent Geospatial Analytics & Urban Data Visualization Project

---

<p align="center">
  <strong>Urban Heat Atlas | Mapping Urban Heat, One Street at a Time.</strong>
</p>
