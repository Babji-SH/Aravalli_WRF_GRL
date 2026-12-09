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
from shapely.vectorized import contains
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER

# ============================================================
# USER INPUT
# ============================================================

default_lh = r"E:\Aravalli_mar\data\default_lh"
lowered_lh = r"E:\Aravalli_mar\data\modified_lh"
newdef_lh  = r"E:\Aravalli_mar\data\new_lh"
mixed_lh   = r"E:\Aravalli_mar\data\New folder"

default_hfx = r"E:\Aravalli_mar\data\default_sen"
lowered_hfx = r"E:\Aravalli_mar\data\modified_sen"
newdef_hfx  = r"E:\Aravalli_mar\data\new_sen"
mixed_hfx   = r"E:\Aravalli_mar\data\modified_sen"

aravalli_shp = r"E:\Aravalli Land use\Aravalli shp\aravalli.shp"
india_shp    = r"E:\study area\IND_shp\india_st.shp"
river_shp    = r"F:\river_shp\Rivers\Rivers.shp"

diff_extent = [71, 78, 22, 30]

# ============================================================
# FUNCTION
# ============================================================

def calculate_11yr_bowen(lh_folder, hfx_folder):

    lh_files = sorted(glob.glob(os.path.join(lh_folder, "*.nc")))
    ds_lh = xr.open_mfdataset(lh_files, combine="nested", concat_dim="Time")

    hfx_files = sorted(glob.glob(os.path.join(hfx_folder, "*.nc")))
    ds_hfx = xr.open_mfdataset(hfx_files, combine="nested", concat_dim="Time")

    if not np.issubdtype(ds_lh["Time"].dtype, np.datetime64):
        time_fix = pd.date_range("2000-01-01",
                                periods=ds_lh.sizes["Time"],
                                freq="D")
        ds_lh = ds_lh.assign_coords(Time=time_fix)
        ds_hfx = ds_hfx.assign_coords(Time=time_fix)

    lh  = ds_lh["LH_daily"]
    hfx = ds_hfx["HFX_daily"]

    lh = lh.where(lh > 1e-6)

    bowen = hfx / lh

    jjas = bowen.sel(Time=bowen["Time.month"].isin([6,7,8,9]))
    climatology = jjas.mean("Time")

    lat = ds_lh["XLAT"]
    lon = ds_lh["XLONG"]

    return climatology, lat, lon

# ============================================================
# LOAD DATA
# ============================================================

bow_def, lat, lon = calculate_11yr_bowen(default_lh, default_hfx)
bow_low, _, _     = calculate_11yr_bowen(lowered_lh, lowered_hfx)
bow_new, _, _     = calculate_11yr_bowen(newdef_lh, newdef_hfx)
bow_mix, _, _     = calculate_11yr_bowen(mixed_lh, mixed_hfx)

# ============================================================
# SHAPEFILES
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
# 🔥 APPLY ONLY ARAVALLI MODIFICATION
# ============================================================

aravalli_union = aravalli.geometry.unary_union
mask_aravalli = contains(aravalli_union, lon.values, lat.values)

mask_aravalli_da = xr.DataArray(
    mask_aravalli,
    dims=("south_north", "west_east"),
    coords={"XLAT": lat, "XLONG": lon}
)


# ============================================================
# DIFFERENCES
# ============================================================

bow_diff_low = bow_low - bow_def
bow_diff_new = bow_new - bow_def
bow_diff_mix = bow_mix - bow_def

# ============================================================
# DOMAIN LIMITS
# ============================================================

min_lon = float(lon.min())
max_lon = float(lon.max())
min_lat = float(lat.min())
max_lat = float(lat.max())

# ============================================================
# PLOTTING
# ============================================================

fig = plt.figure(figsize=(18, 10), dpi=600)
proj = ccrs.PlateCarree()

axes = [
    fig.add_subplot(2,4,1, projection=proj),
    fig.add_subplot(2,4,2, projection=proj),
    fig.add_subplot(2,4,3, projection=proj),
    fig.add_subplot(2,4,4, projection=proj),
    fig.add_subplot(2,4,5, projection=proj),
    fig.add_subplot(2,4,6, projection=proj),
    fig.add_subplot(2,4,7, projection=proj)
]

titles = [
    "(a) Default (Bowen Ratio)",
    "(b) Lowered Orography",
    "(c) New Aravalli Definition",
    "(d) Mixed Vegetation",
    "(e) Diff Lowered",
    "(f) Diff NewDef",
    "(g) Diff Mixed"
]

data_list = [
    bow_def,
    bow_low,
    bow_new,
    bow_mix,
    bow_diff_low,
    bow_diff_new,
    bow_diff_mix
]

for ax, data, title in zip(axes, data_list, titles):

    if "Diff" in title:

        ax.set_extent(diff_extent, crs=proj)
        cmap = cmocean.cm.balance
        vmin, vmax = -2, 2

        xticks = np.arange(71, 79, 2)
        yticks = np.arange(22, 31, 2)

    else:

        ax.set_extent([min_lon, max_lon, min_lat, max_lat], crs=proj)
        cmap = "RdYlBu_r"
        vmin, vmax = 0, 5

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

    # 🔥 BOLD ticks (same positions)
    ax.tick_params(labelsize=10, width=1.5)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontweight('bold')

    ax.add_geometries(india.geometry, proj,
                      facecolor="none", edgecolor="black", linewidth=1)

    ax.add_geometries(aravalli.geometry, proj,
                      facecolor="none", edgecolor="red", linewidth=1.5)

    ax.add_geometries(rivers.geometry, proj,
                      facecolor="none", edgecolor="#A62E82", linewidth=0.3)

    ax.coastlines(linewidth=0.8)

    # 🔥 bold titles
    ax.set_title(title, fontsize=12, fontweight="bold")

# ============================================================
# COLORBARS
# ============================================================

cax1 = fig.add_axes([0.92, 0.55, 0.02, 0.30])
fig.colorbar(
    plt.cm.ScalarMappable(cmap="RdYlBu_r",
                          norm=plt.Normalize(0, 5)),
    cax=cax1,
    label="Bowen Ratio (H/LE)"
)

cax2 = fig.add_axes([0.92, 0.15, 0.02, 0.30])
fig.colorbar(
    plt.cm.ScalarMappable(cmap=cmocean.cm.balance,
                          norm=plt.Normalize(-2, 2)),
    cax=cax2,
    label="Difference (Bowen Ratio)"
)

# ============================================================
# SAVE
# ============================================================

plt.savefig("Final_Bowen_Clean.png",
            dpi=600, bbox_inches="tight")

plt.show()

print("✅ Saved: Final_Bowen_Clean.png")
