# ============================================================
# IMPORTS
# ============================================================

import xarray as xr
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import geopandas as gpd
import glob
import os
import cmocean
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER

# ============================================================
# USER INPUT
# ============================================================

default_folder = r"E:\Aravalli_jan\default_experiment"
lowered_folder = r"E:\Aravalli_jan\lowered_experiment"
newdef_folder  = r"E:\Aravalli_jan\newdef_experiment"
mixed_folder   = r"E:\Aravalli_jan\landuse05"

aravalli_shp = r"E:\Aravalli Land use\Aravalli shp\aravalli.shp"
india_shp    = r"E:\study area\IND_shp\india_st.shp"
river_shp    = r"F:\river_shp\Rivers\Rivers.shp"

diff_extent = [71, 78, 22, 30]

# ============================================================
# FUNCTION: 11-YEAR JJAS MEAN
# ============================================================

def calculate_11yr_mean(folder_path):

    files = sorted(glob.glob(os.path.join(folder_path, "*.nc")))
    ds = xr.open_mfdataset(files, combine="nested", concat_dim="Time")

    if not np.issubdtype(ds["Time"].dtype, np.datetime64):
        ds = ds.assign_coords(
            Time=pd.date_range("2000-01-01",
                               periods=ds.sizes["Time"],
                               freq="D")
        )

    rain = ds["daily_rain"]
    jjas = rain.sel(Time=rain["Time.month"].isin([6,7,8,9]))

    climatology = jjas.mean("Time")

    lat = ds["XLAT"].isel(Time=0)
    lon = ds["XLONG"].isel(Time=0)

    return climatology, lat, lon

# ============================================================
# LOAD DATA
# ============================================================

rain_def, lat, lon = calculate_11yr_mean(default_folder)
rain_low, _, _     = calculate_11yr_mean(lowered_folder)
rain_new, _, _     = calculate_11yr_mean(newdef_folder)
rain_mix, _, _     = calculate_11yr_mean(mixed_folder)

# ============================================================
# DIFFERENCES
# ============================================================

rain_diff_low = rain_low - rain_def
rain_diff_new = rain_new - rain_def
rain_diff_mix = rain_mix - rain_def

# ============================================================
# LOAD SHAPEFILES
# ============================================================

aravalli = gpd.read_file(aravalli_shp)
india    = gpd.read_file(india_shp)
rivers   = gpd.read_file(river_shp)

for shp in [aravalli, india, rivers]:
    if shp.crs is None:
        shp.set_crs(epsg=4326, inplace=True)
    else:
        shp.to_crs(epsg=4326, inplace=True)

india = india.dissolve()

# ============================================================
# DOMAIN LIMITS
# ============================================================

min_lon = float(lon.min())
max_lon = float(lon.max())
min_lat = float(lat.min())
max_lat = float(lat.max())

# ============================================================
# PLOTTING (4 + 3)
# ============================================================

fig = plt.figure(figsize=(18, 10), dpi=520)
proj = ccrs.PlateCarree()

axes = [
    # Top row (4 experiments)
    fig.add_subplot(2,4,1, projection=proj),
    fig.add_subplot(2,4,2, projection=proj),
    fig.add_subplot(2,4,3, projection=proj),
    fig.add_subplot(2,4,4, projection=proj),

    # Bottom row (3 differences)
    fig.add_subplot(2,4,5, projection=proj),
    fig.add_subplot(2,4,6, projection=proj),
    fig.add_subplot(2,4,7, projection=proj)
]

titles = [
    "Default Orography",
    "Lowered Orography (-100 m)",
    "New Aravalli Definition",
    "Mixed Forest (Aravalli)",

    "Difference (Lowered - Default)",
    "Difference (NewDef - Default)",
    "Difference (MixedForest - Default)"
]

data_list = [
    rain_def,
    rain_low,
    rain_new,
    rain_mix,

    rain_diff_low,
    rain_diff_new,
    rain_diff_mix
]

# ============================================================
# LOOP FOR PLOTTING
# ============================================================

for ax, data, title in zip(axes, data_list, titles):

    if "Difference" in title:

        ax.set_extent(diff_extent, crs=proj)
        cmap = cmocean.cm.balance
        vmin, vmax = -5, 5

        xticks = np.arange(71, 79, 2)
        yticks = np.arange(22, 31, 2)

    else:

        ax.set_extent([min_lon, max_lon, min_lat, max_lat], crs=proj)
        cmap = "YlGnBu"
        vmin, vmax = 0, 25

        xticks = np.arange(np.floor(min_lon), np.ceil(max_lon)+1, 5)
        yticks = np.arange(np.floor(min_lat), np.ceil(max_lat)+1, 5)

    mesh = ax.pcolormesh(
        lon, lat, data,
        cmap=cmap,
        shading="auto",
        vmin=vmin,
        vmax=vmax,
        transform=proj
    )

    ax.set_xticks(xticks)
    ax.set_yticks(yticks)
    ax.xaxis.set_major_formatter(LONGITUDE_FORMATTER)
    ax.yaxis.set_major_formatter(LATITUDE_FORMATTER)

    ax.tick_params(labelsize=10, width=1.5)
    plt.setp(ax.get_xticklabels(), fontweight='bold')
    plt.setp(ax.get_yticklabels(), fontweight='bold')

    ax.add_geometries(india.geometry, proj,
                      facecolor="none", edgecolor="black", linewidth=1)

    ax.add_geometries(aravalli.geometry, proj,
                      facecolor="none", edgecolor="red", linewidth=1.5)

    ax.add_geometries(rivers.geometry, proj,
                      facecolor="none", edgecolor="#A62E82", linewidth=0.3)

    ax.coastlines(linewidth=0.8)
    ax.set_title(title, fontsize=11, fontweight="bold")

# ============================================================
# COLORBARS
# ============================================================

cax1 = fig.add_axes([0.92, 0.55, 0.02, 0.30])
fig.colorbar(
    plt.cm.ScalarMappable(cmap="YlGnBu",
                          norm=plt.Normalize(0, 25)),
    cax=cax1,
    label="Rainfall (mm/day)"
)

cax2 = fig.add_axes([0.92, 0.15, 0.02, 0.30])
fig.colorbar(
    plt.cm.ScalarMappable(cmap=cmocean.cm.balance,
                          norm=plt.Normalize(-5, 5)),
    cax=cax2,
    label="Difference (mm/day)"
)

# ============================================================
# SAVE FIGURE
# ============================================================

plt.savefig("JJAS_Rainfall_Comparison_4plus3.png",
            dpi=600, bbox_inches="tight")

plt.show()

print("Saved: JJAS_Rainfall_Comparison_4plus3.png")
