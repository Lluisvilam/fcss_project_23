import os
import json
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import Point
from pyproj import Transformer

src_path = os.path.dirname(os.path.abspath(__file__))
dir_path = os.path.dirname(src_path)

data_path = os.path.join(dir_path, "data")
outputs_path = os.path.join(dir_path, "outputs")

districts_path = os.path.join(data_path, "final_geo.geojson")
metro_stations_path = os.path.join(data_path, "madrid_metro_stations_with_district.geojson")

districts = gpd.read_file(districts_path) 

with open(metro_stations_path, "r", encoding="utf-8") as f:
    data = json.load(f)
gdf = gpd.GeoDataFrame.from_features(data["features"])
metro = gdf.set_crs("EPSG:4326")

print("districts CRS:", districts.crs)
print("metro CRS:", metro.crs)
print("Districts:", len(districts), "Metro stations:", len(metro))

districts["stations_km2"] = districts["number_metro_stations"] / districts["area_km2"]
districts["stations_10k_population"] = districts["number_metro_stations"] / (districts["population"] / 10000)
districts["population_station"] = districts["population"] / districts["number_metro_stations"].replace(0, pd.NA)

def export_vis_standard(fig, name):
    path = os.path.join(outputs_path, name)
    fig.savefig(path, dpi=200, bbox_inches="tight")
    print("Saved:", path)

fig, ax = plt.subplots(figsize=(8, 8))
districts.boundary.plot(ax=ax, linewidth=1)
ax.set_title("Madrid districts")
ax.axis("off")
export_vis_standard(fig, "01_boundaries.png")
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 9))
districts.plot(column="population_density", ax=ax, legend=True)
districts.boundary.plot(ax=ax, linewidth=0.6)
ax.set_title("Population density by district")
ax.axis("off")
export_vis_standard(fig, "02_population_density.png")
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 9))
districts.plot(column="stations_km2", ax=ax, legend=True)
districts.boundary.plot(ax=ax, linewidth=0.6)
ax.set_title("Metro station density (stations per km²)")
ax.axis("off")
export_vis_standard(fig, "03_stations_per_km2.png")
plt.close(fig)


fig, ax = plt.subplots(figsize=(9, 9))
districts.plot(column="stations_10k_population", ax=ax, legend=True)
districts.boundary.plot(ax=ax, linewidth=0.6)
ax.set_title("Metro accessibility: stations per 10k residents")
ax.axis("off")
export_vis_standard(fig, "04_stations_10k_population.png")
plt.close(fig)

metro_utm = metro.to_crs(districts.crs)

fig, ax = plt.subplots(figsize=(9, 9))
districts.plot(column="population_density", ax=ax, legend=True)
districts.boundary.plot(ax=ax, linewidth=0.6)
metro_utm.plot(ax=ax, markersize=10, alpha=0.7)
ax.set_title("Population density + Metro stations")
ax.axis("off")
export_vis_standard(fig, "05_pop_density_metro.png")
plt.close(fig)

transformer = Transformer.from_crs("EPSG:4326", districts.crs, always_xy=True)
sol_x, sol_y = transformer.transform(-3.7035, 40.4169)
sol_point = Point(sol_x, sol_y)

districts["rep_point"] = districts.geometry.representative_point()
districts["dist_to_center_km"] = districts["rep_point"].distance(sol_point) / 1000

def band(d):
    if d <= districts["dist_to_center_km"].quantile(0.33):
        return "Central"
    if d <=  districts["dist_to_center_km"].quantile(0.66):
        return "Intermediate"
    return "Peripheral"

districts["centrality"] = districts["dist_to_center_km"].apply(band)

fig, ax = plt.subplots(figsize=(9, 9))
districts.plot(column="centrality", ax=ax, legend=True)
districts.boundary.plot(ax=ax, linewidth=0.6)
ax.set_title("Central vs Peripheral districts")
ax.axis("off")
export_vis_standard(fig, "06_centrality.png")
plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 9))
districts.plot(column="population_station", ax=ax, legend=True)
districts.boundary.plot(ax=ax, linewidth=0.6)
ax.set_title("Population per metro station")
ax.axis("off")
export_vis_standard(fig, "07_population_station.png")
plt.close(fig)
