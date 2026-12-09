# ============================================================
# IMPORTS
# ============================================================

import xarray as xr
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import geopandas as gpd
import glob
import os
from shapely.vectorized import contains
from scipy.stats import gaussian_kde


plt.rcParams.update({
    "font.size": 14,
    "font.weight": "bold",
    "axes.labelweight": "bold",
    "axes.titleweight": "bold"
})

# ============================================================
# USER INPUT
# ============================================================

default_folder = r"E:\Aravalli_jan\default_experiment"
lowered_folder = r"E:\Aravalli_jan\lowered_experiment"
newdef_folder  = r"E:\Aravalli_jan\newdef_experiment"
mixed_folder   = r"E:\Aravalli_jan\lu02"

aravalli_shp = r"E:\Aravalli Land use\Aravalli shp\aravalli.shp"

# ============================================================
# LOAD SHAPEFILE
# ============================================================

aravalli = gpd.read_file(aravalli_shp)
aravalli = aravalli.to_crs(epsg=4326)
polygon = aravalli.unary_union

# ============================================================
# FUNCTION
# ============================================================

def extract_month_avg(folder_path, month, is_mixed=False):

    files = sorted(glob.glob(os.path.join(folder_path, "*.nc")))
    ds = xr.open_mfdataset(files, combine="nested", concat_dim="Time")

    if not np.issubdtype(ds["Time"].dtype, np.datetime64):
        ds = ds.assign_coords(
            Time=pd.date_range("2014-01-01",
                               periods=ds.sizes["Time"],
                               freq="D")
        )

    rain = ds["daily_rain"]
    lat  = ds["XLAT"].isel(Time=0).values
    lon  = ds["XLONG"].isel(Time=0).values

    mask = contains(polygon, lon, lat)

    data = rain.sel(Time=rain["Time.month"] == month)
    data_masked = data.where(mask)

    data_avg = data_masked.mean(dim=["south_north", "west_east"])

    return data_avg.values.flatten()

# ============================================================
# MONTHS
# ============================================================

months = [6, 7, 8, 9]
month_names = ["June", "July", "August", "September"]

# ============================================================
# PLOT SETUP
# ============================================================

fig, axes = plt.subplots(2, 2, figsize=(16,12), dpi=300)
axes = axes.flatten()

# ============================================================
# LOOP
# ============================================================

for i, (month, name) in enumerate(zip(months, month_names)):

    rain_def = extract_month_avg(default_folder, month)
    rain_low = extract_month_avg(lowered_folder, month)
    rain_new = extract_month_avg(newdef_folder, month)
    rain_mix = extract_month_avg(mixed_folder, month, is_mixed=True)

    # Remove NaNs
    rain_def = rain_def[~np.isnan(rain_def)]
    rain_low = rain_low[~np.isnan(rain_low)]
    rain_new = rain_new[~np.isnan(rain_new)]
    rain_mix = rain_mix[~np.isnan(rain_mix)]

    # Filtering (same as histogram)
    if month == 9:
        lim = 12
    else:
        lim = 28

    rain_def = rain_def[(rain_def >= 0) & (rain_def <= lim)]
    rain_low = rain_low[(rain_low >= 0) & (rain_low <= lim)]
    rain_new = rain_new[(rain_new >= 0) & (rain_new <= lim)]
    rain_mix = rain_mix[(rain_mix >= 0) & (rain_mix <= lim)]

    # ========================================================
    # KDE (PDF)
    # ========================================================

    kde_def = gaussian_kde(rain_def)
    kde_low = gaussian_kde(rain_low)
    kde_new = gaussian_kde(rain_new)
    kde_mix = gaussian_kde(rain_mix)

    xmin = min(rain_def.min(), rain_low.min(), rain_new.min(), rain_mix.min())
    xmax = max(rain_def.max(), rain_low.max(), rain_new.max(), rain_mix.max())

    x = np.linspace(xmin, xmax, 1000)

    pdf_def = kde_def(x)
    pdf_low = kde_low(x)
    pdf_new = kde_new(x)
    pdf_mix = kde_mix(x)

    # ========================================================
    # PLOT
    # ========================================================

    ax = axes[i]

    ax.plot(x, pdf_def, 'blue', linewidth=2, label='Default')
    ax.plot(x, pdf_low, 'red', linewidth=2, label='Lowered elevation(-100m)')
    ax.plot(x, pdf_new, 'green', linewidth=2, label='Newdef-Aravalli')
    ax.plot(x, pdf_mix, 'purple', linewidth=2, label='Mixed Forest')

    ax.set_title(f"({chr(97+i)}) {name}", fontsize=17, fontweight='bold')

    ax.grid(True)

# ============================================================
# COMMON LABELS
# ============================================================

fig.text(0.5, 0.04, "Rainfall (mm)", ha='center', fontsize=18, fontweight='bold')
fig.text(0.04, 0.5, "Probability Density Function (PDF)", va='center',
         rotation='vertical', fontsize=18, fontweight='bold')

# ============================================================
# LEGEND
# ============================================================

handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc='upper right', fontsize=14)

# ============================================================
# TITLE
# ============================================================

fig.suptitle("Rainfall PDF Distribution (2014 - 2024)",
             fontsize=24, fontweight='bold')

plt.tight_layout(rect=[0.05, 0.05, 0.95, 0.95])

# ============================================================
# SAVE
# ============================================================

plt.savefig("JJAS_PDF_4Panel.png", dpi=600, bbox_inches="tight")

plt.show()

print("Saved: JJAS_PDF_4Panel.png")
