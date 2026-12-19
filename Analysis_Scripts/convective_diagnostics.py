# MCAPE
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr
from cartopy.mpl.gridliner import LONGITUDE_FORMATTER, LATITUDE_FORMATTER
from scipy.stats import ttest_rel

# Year-wise JJAS mean CAPE/CIN files (one value per year, 2014-2024)
control_file = "data/cape_cin/default_HGT_JJAS_Yearwise_Mean_CAPE_CIN_2014_2024.nc"
modified_file = "data/cape_cin/Modified_HGT_JJAS_Yearwise_Mean_CAPE_CIN_2014_2024.nc"
newdef_file = "data/cape_cin/new_defination_JJAS_Yearwise_Mean_CAPE_CIN_2014_2024.nc"

india_states_shp = "shapefiles/india_st.shp"
aravalli_shp = "shapefiles/aravalli.shp"

india_states = gpd.read_file(india_states_shp).set_crs(epsg=4326, allow_override=True).to_crs(epsg=4326)
india = india_states.dissolve()
aravalli = gpd.read_file(aravalli_shp).set_crs(epsg=4326, allow_override=True).to_crs(epsg=4326)

ds_control = xr.open_dataset(control_file)
ds_modified = xr.open_dataset(modified_file)
ds_newdef = xr.open_dataset(newdef_file)

lat = ds_control["XLAT"].values
lon = ds_control["XLONG"].values

# arrays have shape (year, south_north, west_east)
cape_control = ds_control["MCAPE"].values
cape_modified = ds_modified["MCAPE"].values
cape_newdef = ds_newdef["MCAPE"].values

# mean differences: Default minus Lowered Orography, Default minus New Aravalli Definition
diff1 = np.nanmean(cape_control, axis=0) - np.nanmean(cape_modified, axis=0)
diff2 = np.nanmean(cape_control, axis=0) - np.nanmean(cape_newdef, axis=0)

# paired t-test across years
t1, p_val1 = ttest_rel(cape_control, cape_modified, axis=0, nan_policy="omit")
t2, p_val2 = ttest_rel(cape_control, cape_newdef, axis=0, nan_policy="omit")

datasets = [diff1, diff2]
p_values = [p_val1, p_val2]
titles = [
    "(a) Default − Modified HGT",
    "(b) Default − New Definition",
]

# model domain limits
min_lon = float(lon.min())
max_lon = float(lon.max())
min_lat = float(lat.min())
max_lat = float(lat.max())

levels = np.arange(-50, 55, 5)

fig, axes = plt.subplots(
    1, 2,
    figsize=(15, 7),
    dpi=600,
    subplot_kw=dict(projection=ccrs.PlateCarree()),
)

for ax, data, p_val, title in zip(axes, datasets, p_values, titles):

    cf = ax.contourf(
        lon, lat, data,
        levels=levels, cmap="RdBu_r", extend="both",
        transform=ccrs.PlateCarree(),
    )

    # hatching where p < 0.05
    ax.contourf(
        lon, lat, p_val,
        levels=[0, 0.05], hatches=["..."], colors="none",
        transform=ccrs.PlateCarree(), zorder=6,
    )

    ax.add_feature(cfeature.COASTLINE.with_scale("10m"), linewidth=0.7, zorder=4)
    ax.add_geometries(
        india.geometry, crs=ccrs.PlateCarree(),
        facecolor="none", edgecolor="black", linewidth=1.1, zorder=5,
    )
    ax.add_geometries(
        aravalli.geometry, crs=ccrs.PlateCarree(),
        facecolor="none", edgecolor="darkgreen", linewidth=1, zorder=10,
    )

    ax.set_xlim(min_lon, max_lon)
    ax.set_ylim(min_lat, max_lat)
    ax.set_extent([min_lon, max_lon, min_lat, max_lat], crs=ccrs.PlateCarree())
    ax.set_adjustable("box")

    xticks = np.arange(np.ceil(min_lon / 5) * 5, np.floor(max_lon / 5) * 5 + 5, 5)
    yticks = np.arange(np.ceil(min_lat / 5) * 5, np.floor(max_lat / 5) * 5 + 5, 5)

    ax.set_xticks(xticks, crs=ccrs.PlateCarree())
    ax.set_yticks(yticks, crs=ccrs.PlateCarree())
    ax.xaxis.set_major_formatter(LONGITUDE_FORMATTER)
    ax.yaxis.set_major_formatter(LATITUDE_FORMATTER)

    ax.tick_params(labelsize=11, width=1.3)
    for lab in ax.get_xticklabels():
        lab.set_fontweight("bold")
    for lab in ax.get_yticklabels():
        lab.set_fontweight("bold")

    ax.gridlines(draw_labels=False, linewidth=0.35, linestyle="--", color="gray", alpha=0.5)
    ax.set_title(title, fontsize=15, fontweight="bold")

cbar = fig.colorbar(cf, ax=axes, orientation="horizontal", pad=0.10, shrink=0.95, aspect=40)
cbar.set_label(r"$\Delta$ MCAPE (J kg$^{-1}$) [Stippled areas: $p < 0.05$]",
               fontsize=13, fontweight="bold")
cbar.set_ticks(np.arange(-50, 51, 10))
cbar.ax.tick_params(labelsize=11, width=1.3)
for t in cbar.ax.get_xticklabels():
    t.set_fontweight("bold")

plt.suptitle("JJAS Mean MCAPE Difference & Paired T-Test Significance (2014–2024)",
             fontsize=16, fontweight="bold")
plt.subplots_adjust(left=0.1, right=0.92, top=0.85, bottom=0.28, wspace=0.008)

plt.savefig("MCAPE_Difference_Hatched_Significance.png", dpi=800, bbox_inches="tight")
plt.show()


# MCIN
# Year-wise JJAS mean CAPE/CIN files (one value per year, 2014-2024)
control_file = "data/cape_cin/default_HGT_JJAS_Yearwise_Mean_CAPE_CIN_2014_2024.nc"
modified_file = "data/cape_cin/Modified_HGT_JJAS_Yearwise_Mean_CAPE_CIN_2014_2024.nc"
newdef_file = "data/cape_cin/new_defination_JJAS_Yearwise_Mean_CAPE_CIN_2014_2024.nc"

india_states_shp = "shapefiles/india_st.shp"
aravalli_shp = "shapefiles/aravalli.shp"

india_states = gpd.read_file(india_states_shp).set_crs(epsg=4326, allow_override=True).to_crs(epsg=4326)
india = india_states.dissolve()
aravalli = gpd.read_file(aravalli_shp).set_crs(epsg=4326, allow_override=True).to_crs(epsg=4326)

ds_control = xr.open_dataset(control_file)
ds_modified = xr.open_dataset(modified_file)
ds_newdef = xr.open_dataset(newdef_file)

lat = ds_control["XLAT"].values
lon = ds_control["XLONG"].values

# arrays have shape (year, south_north, west_east)
cin_control = ds_control["MCIN"].values
cin_modified = ds_modified["MCIN"].values
cin_newdef = ds_newdef["MCIN"].values

# mean differences: Default minus Lowered Orography, Default minus New Aravalli Definition
diff1 = np.nanmean(cin_control, axis=0) - np.nanmean(cin_modified, axis=0)
diff2 = np.nanmean(cin_control, axis=0) - np.nanmean(cin_newdef, axis=0)

# paired t-test across years
t1, p_val1 = ttest_rel(cin_control, cin_modified, axis=0, nan_policy="omit")
t2, p_val2 = ttest_rel(cin_control, cin_newdef, axis=0, nan_policy="omit")

datasets = [diff1, diff2]
p_values = [p_val1, p_val2]
titles = [
    "(a) Default − Modified HGT",
    "(b) Default − New Definition",
]

# model domain limits
min_lon = float(lon.min())
max_lon = float(lon.max())
min_lat = float(lat.min())
max_lat = float(lat.max())

levels = np.arange(-10, 10.5, 2.5)

fig, axes = plt.subplots(
    1, 2,
    figsize=(15, 7),
    dpi=600,
    subplot_kw=dict(projection=ccrs.PlateCarree()),
)

for ax, data, p_val, title in zip(axes, datasets, p_values, titles):

    cf = ax.contourf(
        lon, lat, data,
        levels=levels, cmap="RdBu_r", extend="both",
        transform=ccrs.PlateCarree(),
    )

    # hatching where p < 0.05
    ax.contourf(
        lon, lat, p_val,
        levels=[0, 0.05], hatches=["..."], colors="none",
        transform=ccrs.PlateCarree(), zorder=6,
    )

    ax.add_feature(cfeature.COASTLINE.with_scale("10m"), linewidth=0.7, zorder=4)
    ax.add_geometries(
        india.geometry, crs=ccrs.PlateCarree(),
        facecolor="none", edgecolor="black", linewidth=1.1, zorder=5,
    )
    ax.add_geometries(
        aravalli.geometry, crs=ccrs.PlateCarree(),
        facecolor="none", edgecolor="darkgreen", linewidth=1, zorder=10,
    )

    ax.set_xlim(min_lon, max_lon)
    ax.set_ylim(min_lat, max_lat)
    ax.set_extent([min_lon, max_lon, min_lat, max_lat], crs=ccrs.PlateCarree())
    ax.set_adjustable("box")

    xticks = np.arange(np.ceil(min_lon / 5) * 5, np.floor(max_lon / 5) * 5 + 5, 5)
    yticks = np.arange(np.ceil(min_lat / 5) * 5, np.floor(max_lat / 5) * 5 + 5, 5)

    ax.set_xticks(xticks, crs=ccrs.PlateCarree())
    ax.set_yticks(yticks, crs=ccrs.PlateCarree())
    ax.xaxis.set_major_formatter(LONGITUDE_FORMATTER)
    ax.yaxis.set_major_formatter(LATITUDE_FORMATTER)

    ax.tick_params(labelsize=11, width=1.3)
    for lab in ax.get_xticklabels():
        lab.set_fontweight("bold")
    for lab in ax.get_yticklabels():
        lab.set_fontweight("bold")

    ax.gridlines(draw_labels=False, linewidth=0.35, linestyle="--", color="gray", alpha=0.5)
    ax.set_title(title, fontsize=15, fontweight="bold")

cbar = fig.colorbar(cf, ax=axes, orientation="horizontal", pad=0.10, shrink=0.95, aspect=40)
cbar.set_label(r"$\Delta$ MCIN (J kg$^{-1}$) [Stippled areas: $p < 0.05$]",
               fontsize=13, fontweight="bold")
cbar.set_ticks(np.arange(-15, 15, 5))
cbar.ax.tick_params(labelsize=11, width=1.3)
for t in cbar.ax.get_xticklabels():
    t.set_fontweight("bold")

plt.suptitle("JJAS Mean MCIN Difference & Paired T-Test Significance (2014–2024)",
             fontsize=16, fontweight="bold")
plt.subplots_adjust(left=0.1, right=0.92, top=0.85, bottom=0.28, wspace=0.008)

plt.savefig("MCIN_Difference_Hatched_Significance.png", dpi=800, bbox_inches="tight")
plt.show()
