import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import geopandas as gpd
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER
from scipy.stats import ttest_rel

# ==========================================================
# INPUT FILES (Yearwise NetCDF files containing time dimension)
# ==========================================================
control_file  = r"C:\Users\Admin\Desktop\Publication\dataset\cape_cin\default_HGT_JJAS_Yearwise_Mean_CAPE_CIN_2014_2024.nc"
modified_file = r"C:\Users\Admin\Desktop\Publication\dataset\cape_cin\Modified_HGT_JJAS_Yearwise_Mean_CAPE_CIN_2014_2024.nc"
newdef_file   = r"C:\Users\Admin\Desktop\Publication\dataset\cape_cin\new_defination_JJAS_Yearwise_Mean_CAPE_CIN_2014_2024.nc"

# ==========================================================
# SHAPEFILES
# ==========================================================
india_states_shp = r"E:\study area\IND_shp\india_st.shp"
aravalli_shp     = r"E:\Aravalli Land use\Aravalli shp\aravalli.shp"

# ==========================================================
# LOAD SHAPEFILES
# ==========================================================
india_states = gpd.read_file(india_states_shp).set_crs(epsg=4326, allow_override=True).to_crs(epsg=4326)
india = india_states.dissolve()

aravalli = gpd.read_file(aravalli_shp).set_crs(epsg=4326, allow_override=True).to_crs(epsg=4326)

# ==========================================================
# READ DATA & COMPUTE T-TESTS (USING MCIN)
# ==========================================================
ds_control  = xr.open_dataset(control_file)
ds_modified = xr.open_dataset(modified_file)
ds_newdef   = xr.open_dataset(newdef_file)

# Extract lat/lon as numpy arrays
lat = ds_control["XLAT"].values
lon = ds_control["XLONG"].values

# Extract MCIN instead of MCAPE (Change variable name if required by your NetCDF, e.g., "MCIN")
cin_control  = ds_control["MCIN"].values   # Shape: (time, lat, lon)
cin_modified = ds_modified["MCIN"].values
cin_newdef   = ds_newdef["MCIN"].values

# Mean differences (Default minus Modified, Default minus New Definition)
diff1 = np.nanmean(cin_control, axis=0) - np.nanmean(cin_modified, axis=0)
diff2 = np.nanmean(cin_control, axis=0) - np.nanmean(cin_newdef, axis=0)

# Paired T-Tests across axis=0 (time)
t1, p_val1 = ttest_rel(cin_control, cin_modified, axis=0, nan_policy="omit")
t2, p_val2 = ttest_rel(cin_control, cin_newdef, axis=0, nan_policy="omit")

datasets = [diff1, diff2]
p_values = [p_val1, p_val2]
titles = [
    "(a) Default − Modified HGT",
    "(b) Default − New Definition"
]

# ==========================================================
# EXACT WRF DOMAIN BOUNDS
# ==========================================================
min_lon = float(lon.min())
max_lon = float(lon.max())
min_lat = float(lat.min())
max_lat = float(lat.max())

# Adjust color scale levels appropriate for CIN differences (typically smaller magnitude than CAPE)
levels = np.arange(-10, 10.5, 2.5)

# ==========================================================
# FIGURE SETUP
# ==========================================================
fig, axes = plt.subplots(
    1, 2,
    figsize=(15, 7),
    dpi=600,
    subplot_kw=dict(projection=ccrs.PlateCarree())
)

for ax, data, p_val, title in zip(axes, datasets, p_values, titles):
    # 1. Base Filled Contour for Differences
    cf = ax.contourf(
        lon, lat, data,
        levels=levels,
        cmap="RdBu_r",
        extend="both",
        transform=ccrs.PlateCarree()
    )

    # 2. Supervisor's Style: Stippling/Hatching for Significance (p < 0.05)
    stipple = ax.contourf(
        lon, lat, p_val,
        levels=[0, 0.05],
        hatches=['...'],
        colors='none',
        transform=ccrs.PlateCarree(),
        zorder=6
    )

    # Coastlines & Boundaries
    ax.add_feature(cfeature.COASTLINE.with_scale("10m"), linewidth=0.7, zorder=4)
    
    ax.add_geometries(
        india.geometry, crs=ccrs.PlateCarree(),
        facecolor="none", edgecolor="black", linewidth=1.1, zorder=5
    )
    
    ax.add_geometries(
        aravalli.geometry, crs=ccrs.PlateCarree(),
        facecolor="none", edgecolor="darkgreen", linewidth=1, zorder=10
    )

    # Domain limits
    ax.set_xlim(min_lon, max_lon)
    ax.set_ylim(min_lat, max_lat)
    ax.set_extent([min_lon, max_lon, min_lat, max_lat], crs=ccrs.PlateCarree())
    ax.set_adjustable("box")

    # Ticks & Formatting
    xticks = np.arange(np.ceil(min_lon/5)*5, np.floor(max_lon/5)*5 + 5, 5)
    yticks = np.arange(np.ceil(min_lat/5)*5, np.floor(max_lat/5)*5 + 5, 5)
    
    ax.set_xticks(xticks, crs=ccrs.PlateCarree())
    ax.set_yticks(yticks, crs=ccrs.PlateCarree())
    ax.xaxis.set_major_formatter(LONGITUDE_FORMATTER)
    ax.yaxis.set_major_formatter(LATITUDE_FORMATTER)
    
    ax.tick_params(labelsize=11, width=1.3)
    for lab in ax.get_xticklabels(): lab.set_fontweight("bold")
    for lab in ax.get_yticklabels(): lab.set_fontweight("bold")

    ax.gridlines(draw_labels=False, linewidth=0.35, linestyle="--", color="gray", alpha=0.5)
    ax.set_title(title, fontsize=15, fontweight="bold")

# ==========================================================
# COLORBAR & LAYOUT
# ==========================================================
cbar = fig.colorbar(cf, ax=axes, orientation="horizontal", pad=0.10, shrink=0.95, aspect=40)
cbar.set_label(r"$\Delta$ MCIN Difference (J kg$^{-1}$) [Stippled areas: $p < 0.05$]", fontsize=13, fontweight="bold")
cbar.set_ticks(np.arange(-15, 15, 5))
cbar.ax.tick_params(labelsize=11, width=1.3)
for t in cbar.ax.get_xticklabels(): t.set_fontweight("bold")

plt.suptitle("JJAS Mean MCIN Difference & Paired T-Test Significance (2014–2024)", fontsize=16, fontweight="bold")
plt.subplots_adjust(left=0.1, right=0.92, top=0.85, bottom=0.28, wspace=0.008)

# ==========================================================
# SAVE & SHOW
# ==========================================================
plt.savefig(
    "MCIN_Difference_Hatched_Significance.png",
    dpi=800,
    bbox_inches="tight"
)
plt.show()
print("Finished plotting MCIN t-test comparison.")
