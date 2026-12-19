import glob
import os

import cartopy.crs as ccrs
import cmocean
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER

# Daily rainfall files (one NetCDF per year) for each experiment,
# and the shapefiles used for the map overlays.
default_folder = "data/rainfall/default_experiment"
lowered_folder = "data/rainfall/lowered_experiment"
newdef_folder = "data/rainfall/newdef_experiment"
mixed_folder = "data/rainfall/mixed_experiment"

aravalli_shp = "shapefiles/aravalli.shp"
india_shp = "shapefiles/india_st.shp"
river_shp = "shapefiles/Rivers.shp"

diff_extent = [71, 78, 22, 30]


def calculate_11yr_mean(folder_path):
    """Mean JJAS daily rainfall over 2014-2024 for one experiment."""
    files = sorted(glob.glob(os.path.join(folder_path, "*.nc")))
    ds = xr.open_mfdataset(files, combine="nested", concat_dim="Time")

    if not np.issubdtype(ds["Time"].dtype, np.datetime64):
        ds = ds.assign_coords(
            Time=pd.date_range("2000-01-01", periods=ds.sizes["Time"], freq="D")
        )

    rain = ds["daily_rain"]
    jjas = rain.sel(Time=rain["Time.month"].isin([6, 7, 8, 9]))
    climatology = jjas.mean("Time")

    lat = ds["XLAT"].isel(Time=0)
    lon = ds["XLONG"].isel(Time=0)

    return climatology, lat, lon


rain_def, lat, lon = calculate_11yr_mean(default_folder)
rain_low, _, _ = calculate_11yr_mean(lowered_folder)
rain_new, _, _ = calculate_11yr_mean(newdef_folder)
rain_mix, _, _ = calculate_11yr_mean(mixed_folder)

# differences relative to the default run
rain_diff_low = rain_low - rain_def
rain_diff_new = rain_new - rain_def
rain_diff_mix = rain_mix - rain_def

# shapefiles
aravalli = gpd.read_file(aravalli_shp)
india = gpd.read_file(india_shp)
rivers = gpd.read_file(river_shp)

for shp in [aravalli, india, rivers]:
    if shp.crs is None:
        shp.set_crs(epsg=4326, inplace=True)
    else:
        shp.to_crs(epsg=4326, inplace=True)

india = india.dissolve()

# model domain limits
min_lon = float(lon.min())
max_lon = float(lon.max())
min_lat = float(lat.min())
max_lat = float(lat.max())

# figure: four experiments on the top row, three differences below
fig = plt.figure(figsize=(18, 10), dpi=520)
proj = ccrs.PlateCarree()

axes = [
    fig.add_subplot(2, 4, 1, projection=proj),
    fig.add_subplot(2, 4, 2, projection=proj),
    fig.add_subplot(2, 4, 3, projection=proj),
    fig.add_subplot(2, 4, 4, projection=proj),
    fig.add_subplot(2, 4, 5, projection=proj),
    fig.add_subplot(2, 4, 6, projection=proj),
    fig.add_subplot(2, 4, 7, projection=proj),
]

titles = [
    "Default Orography",
    "Lowered Orography (-100 m)",
    "New Aravalli Definition",
    "Mixed Forest (Aravalli)",
    "Difference (Lowered - Default)",
    "Difference (NewDef - Default)",
    "Difference (MixedForest - Default)",
]

data_list = [
    rain_def,
    rain_low,
    rain_new,
    rain_mix,
    rain_diff_low,
    rain_diff_new,
    rain_diff_mix,
]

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
        xticks = np.arange(np.floor(min_lon), np.ceil(max_lon) + 1, 5)
        yticks = np.arange(np.floor(min_lat), np.ceil(max_lat) + 1, 5)

    ax.pcolormesh(
        lon, lat, data,
        cmap=cmap, shading="auto", vmin=vmin, vmax=vmax, transform=proj,
    )

    ax.set_xticks(xticks)
    ax.set_yticks(yticks)
    ax.xaxis.set_major_formatter(LONGITUDE_FORMATTER)
    ax.yaxis.set_major_formatter(LATITUDE_FORMATTER)

    ax.tick_params(labelsize=10, width=1.5)
    plt.setp(ax.get_xticklabels(), fontweight="bold")
    plt.setp(ax.get_yticklabels(), fontweight="bold")

    ax.add_geometries(india.geometry, proj,
                      facecolor="none", edgecolor="black", linewidth=1)
    ax.add_geometries(aravalli.geometry, proj,
                      facecolor="none", edgecolor="red", linewidth=1.5)
    ax.add_geometries(rivers.geometry, proj,
                      facecolor="none", edgecolor="#A62E82", linewidth=0.3)

    ax.coastlines(linewidth=0.8)
    ax.set_title(title, fontsize=11, fontweight="bold")

# colorbars
cax1 = fig.add_axes([0.92, 0.55, 0.02, 0.30])
fig.colorbar(
    plt.cm.ScalarMappable(cmap="YlGnBu", norm=plt.Normalize(0, 25)),
    cax=cax1, label="Rainfall (mm/day)",
)

cax2 = fig.add_axes([0.92, 0.15, 0.02, 0.30])
fig.colorbar(
    plt.cm.ScalarMappable(cmap=cmocean.cm.balance, norm=plt.Normalize(-5, 5)),
    cax=cax2, label="Difference (mm/day)",
)

plt.savefig("JJAS_Rainfall_Comparison_4plus3.png", dpi=600, bbox_inches="tight")
plt.show()


# ----- Daily rainfall PDFs over the Aravalli region -----

import glob
import os

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr
from scipy.stats import gaussian_kde
from shapely.vectorized import contains

plt.rcParams.update({
    "font.size": 14,
    "font.weight": "bold",
    "axes.labelweight": "bold",
    "axes.titleweight": "bold",
})

# Daily rainfall files (one NetCDF per year) for each experiment
default_folder = "data/rainfall/default_experiment"
lowered_folder = "data/rainfall/lowered_experiment"
newdef_folder = "data/rainfall/newdef_experiment"
mixed_folder = "data/rainfall/mixed_experiment"

aravalli_shp = "shapefiles/aravalli.shp"

aravalli = gpd.read_file(aravalli_shp).to_crs(epsg=4326)
polygon = aravalli.unary_union


def extract_month_avg(folder_path, month):
    """Area-mean daily rainfall over the Aravalli polygon for one calendar month."""
    files = sorted(glob.glob(os.path.join(folder_path, "*.nc")))
    ds = xr.open_mfdataset(files, combine="nested", concat_dim="Time")

    if not np.issubdtype(ds["Time"].dtype, np.datetime64):
        ds = ds.assign_coords(
            Time=pd.date_range("2014-01-01", periods=ds.sizes["Time"], freq="D")
        )

    rain = ds["daily_rain"]
    lat = ds["XLAT"].isel(Time=0).values
    lon = ds["XLONG"].isel(Time=0).values

    mask = contains(polygon, lon, lat)

    data = rain.sel(Time=rain["Time.month"] == month)
    data_masked = data.where(mask)
    data_avg = data_masked.mean(dim=["south_north", "west_east"])

    return data_avg.values.flatten()


months = [6, 7, 8, 9]
month_names = ["June", "July", "August", "September"]

fig, axes = plt.subplots(2, 2, figsize=(16, 12), dpi=300)
axes = axes.flatten()

for i, (month, name) in enumerate(zip(months, month_names)):

    rain_def = extract_month_avg(default_folder, month)
    rain_low = extract_month_avg(lowered_folder, month)
    rain_new = extract_month_avg(newdef_folder, month)
    rain_mix = extract_month_avg(mixed_folder, month)

    # drop missing values
    rain_def = rain_def[~np.isnan(rain_def)]
    rain_low = rain_low[~np.isnan(rain_low)]
    rain_new = rain_new[~np.isnan(rain_new)]
    rain_mix = rain_mix[~np.isnan(rain_mix)]

    # upper rainfall limit used for the PDFs (mm/day)
    if month == 9:
        lim = 12
    else:
        lim = 28

    rain_def = rain_def[(rain_def >= 0) & (rain_def <= lim)]
    rain_low = rain_low[(rain_low >= 0) & (rain_low <= lim)]
    rain_new = rain_new[(rain_new >= 0) & (rain_new <= lim)]
    rain_mix = rain_mix[(rain_mix >= 0) & (rain_mix <= lim)]

    # kernel density estimate of each distribution
    kde_def = gaussian_kde(rain_def)
    kde_low = gaussian_kde(rain_low)
    kde_new = gaussian_kde(rain_new)
    kde_mix = gaussian_kde(rain_mix)

    xmin = min(rain_def.min(), rain_low.min(), rain_new.min(), rain_mix.min())
    xmax = max(rain_def.max(), rain_low.max(), rain_new.max(), rain_mix.max())
    x = np.linspace(xmin, xmax, 1000)

    ax = axes[i]
    ax.plot(x, kde_def(x), "blue", linewidth=2, label="Default")
    ax.plot(x, kde_low(x), "red", linewidth=2, label="Lowered elevation(-100m)")
    ax.plot(x, kde_new(x), "green", linewidth=2, label="Newdef-Aravalli")
    ax.plot(x, kde_mix(x), "purple", linewidth=2, label="Mixed Forest")

    ax.set_title(f"({chr(97 + i)}) {name}", fontsize=17, fontweight="bold")
    ax.grid(True)

fig.text(0.5, 0.04, "Rainfall (mm)", ha="center", fontsize=18, fontweight="bold")
fig.text(0.04, 0.5, "Probability Density Function (PDF)", va="center",
         rotation="vertical", fontsize=18, fontweight="bold")

handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper right", fontsize=14)

fig.suptitle("Rainfall PDF Distribution (2014 - 2024)", fontsize=24, fontweight="bold")
plt.tight_layout(rect=[0.05, 0.05, 0.95, 0.95])

plt.savefig("JJAS_PDF_4Panel.png", dpi=600, bbox_inches="tight")
plt.show()
