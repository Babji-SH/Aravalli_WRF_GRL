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
