# Urban Heat Atlas
### Street-Level Urban Heat Island Mapping Platform

Urban Heat Atlas is a WebGIS-based platform developed to visualize and explore street-level urban heat island (UHI) analysis results in Konak, Izmir, T??rkiye.

The platform transforms spatial analysis outputs into an interactive dashboard, allowing users to examine street-level environmental characteristics and compare urban heat island indicators.

## Key Features

- Interactive street-level map visualization
- OpenStreetMap basemap integration
- Street-level attribute inspection
- Dynamic filtering by analysis variables
- Urban heat island classification visualization
- Statistical charts and descriptive analytics
- Key performance indicators (KPIs)
- Data catalogue and methodology documentation
- CSV data export

## Technology Stack

- Python
- Streamlit
- GeoPandas
- Pandas
- NumPy
- Folium
- Plotly
- QGIS
- GeoPackage
- OpenStreetMap

## Project Structure

```text
URBAN_HEAT_ATLAS/
????????? app/
???   ????????? main.py
???   ????????? data_loader.py
????????? assets/
????????? data/
????????? README.md
????????? requirements.txt
????????? .gitignore
```

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd urban-heat-atlas
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python -m streamlit run app/main.py
```

Open the local application:

```text
http://localhost:8501
```

## Methodology

The platform presents existing QGIS-based spatial analysis results through an interactive web interface.

The analysis considers multiple street-level characteristics, including:

- Surface temperature
- Road material
- Traffic density
- Road width
- Vegetation and shade
- Covered structures
- Transportation infrastructure

The resulting indicators are used to visualize and explore urban heat island conditions across the study area.

## Study Area

Konak, Izmir, T??rkiye.

## Project Scope

Urban Heat Atlas is a visualization and spatial exploration platform. It presents existing analysis outputs and does not independently generate temperature forecasts or future climate scenarios.

## Data and Usage

The project uses geospatial datasets and analysis outputs prepared for the study area.

Data redistribution rights and applicable source licenses should be checked before public redistribution.

## Author

Developed as an independent geospatial analytics and urban data visualization project.