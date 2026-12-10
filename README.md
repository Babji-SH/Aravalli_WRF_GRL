# Reproducibility Package: Rainfall Sensitivity to Aravalli Orographic and Land-Surface Modification

This repository is the reproducibility package for the manuscript:

**Rainfall Sensitivity to Aravalli Orographic and Land-Surface Modification**
Babji S. H., Amey Pathak, Ranjan Kumar, Raghu Murtugudde

- Archive DOI: [10.5281/zenodo.25021778](https://doi.org/10.5281/zenodo.25021778)

## Summary

WRF-ARW simulations of the June–September (JJAS) monsoon over the Aravalli Range, 2014–2024, with four experiments that share identical large-scale forcing and sea-surface temperatures, used to isolate regional rainfall responses to terrain and land-surface modification.

## Modelling setup

| Item | Setting |
|---|---|
| Model | WRF-ARW v4.7.1, two-way nested (d01 27 km, 136 × 159; d02 9 km, 223 × 226), Mercator, centred 26.5°N 74.58°E, 35 vertical levels |
| Simulation period | JJAS, 2014–2024 |
| Initial and boundary data | NCEP FNL (1° × 1°, 6-hourly) |
| Land use | MODIS MCD12C1 (500 m) |
| Observations for evaluation | IMD gridded daily rainfall (0.25° × 0.25°) |
| Land-surface / radiation | Noah LSM; RRTMG shortwave and longwave |
| Selected physics | Microphysics: Ferrier; Cumulus: Grell-Freitas; PBL: YSU |
| Physics sensitivity | Baseline run WRF01 for 2020 (WSM6, Kain-Fritsch, YSU); 37 combinations of 5 microphysics, 4 cumulus and 3 PBL schemes evaluated against IMD (bias, MAE, RMSE, CC) |

## Experiments

| Experiment | Description |
|---|---|
| Default | Reference simulation with original model terrain and MODIS-derived land use |
| Lowered Orography (−100 m) | Elevation across the Aravalli region uniformly reduced by 100 m; land use unchanged |
| New Aravalli Definition | Revised Aravalli delineation (local relief of at least 100 m within designated districts); terrain outside it set to base level, land use inside converted to built-up, with GREENFRAC and LAI modified (combined terrain and land-surface change) |
| Mixed Forest | Original terrain; land use and land-surface characteristics across the Aravalli region changed to mixed forest |

Definitions: `WRF_Configuration/experiment_settings.csv`.

## Repository layout

```
Aravalli_WRF_GRL/
├── README.md
├── WRF_Configuration/
│   ├── namelist.input
│   ├── namelist.wps
│   └── experiment_settings.csv
├── Physics_Sensitivity/
│   └── 37_experiments_evaluation.csv
├── Analysis_Scripts/
│   ├── rainfall_analysis.py
│   ├── rainfall_pdf.py
│   ├── Bowen_ratio.py
│   ├── cape_analysis.py
│   ├── cin_analysis.py
│   └── gravity_wave_analysis.py
└── Processed_Data/
    ├── Figure2_Rainfall/
    ├── Figure3_Surface_Processes/
    ├── Figure4_Atmospheric_Diagnostics/
    ├── Figure5_Convective_Diagnostics/
    └── Supplementary_Figures/
```

`LICENSE` and `CITATION.cff` are also in the repository root.

- `WRF_Configuration/`: WRF/WPS namelists and the definition of the four experiments.
- `Physics_Sensitivity/`: evaluation statistics (Bias, MAE, RMSE, CC) of the 37 physics combinations (Supplementary Figure S1).
- `Analysis_Scripts/`: Python scripts that produce the figures from the processed data.
- `Processed_Data/`: description of the processed NetCDF files used for each figure. The files themselves are archived on Zenodo (DOI above) because of their size; raw `wrfout` files are not included.

## Software

Python 3 with: `xarray`, `numpy`, `matplotlib`, `cartopy`, `wrf-python`, `geopandas`, `scipy`.

## How to reproduce each figure

Download the data archive from Zenodo (https://doi.org/10.5281/zenodo.25021778) and extract it into a `data/` folder at the repository root. Put the shapefiles (`aravalli.shp`, `india_st.shp`, `Rivers.shp`) in `shapefiles/`. Then run each script from the repository root; paths inside the scripts are relative.

| Figure | Content | Script | Input data |
|---|---|---|---|
| Fig. 1 | Domains, topography, experiments, conceptual framework | (schematic) | none |
| Fig. 2 | Mean JJAS rainfall, differences, daily rainfall PDFs | `Analysis_Scripts/rainfall_analysis.py`, `Analysis_Scripts/rainfall_pdf.py` | `Processed_Data/Figure2_Rainfall/` |
| Fig. 3 | Bowen ratio, evapotranspiration, soil moisture differences | `Analysis_Scripts/Bowen_ratio.py` (Bowen ratio) | `Processed_Data/Figure3_Surface_Processes/` |
| Fig. 4 | 850-hPa circulation, 700-hPa vertical motion, moisture-flux convergence, rainfall | not included yet | `Processed_Data/Figure4_Atmospheric_Diagnostics/` |
| Fig. 5 | MCAPE and MCIN differences | `Analysis_Scripts/cape_analysis.py`, `Analysis_Scripts/cin_analysis.py` | `Processed_Data/Figure5_Convective_Diagnostics/` |
| Supp. Figs. | Physics evaluation (S1), Bowen ratio for all experiments (S2), year-wise and leave-one-year-out rainfall (S3, S4), percentage differences with significance (S5), gravity-wave diagnostics (S6, S7) | as applicable, incl. `Analysis_Scripts/gravity_wave_analysis.py` | `Processed_Data/Supplementary_Figures/` |


## Data not included (cite original sources)

- Raw WRF output (`wrfout*`, several TB): available from the corresponding author on request; the configuration files here allow re-running.
- NCEP FNL: NCEP/NCAR, Research Data Archive.
- IMD gridded rainfall: India Meteorological Department (Pai et al., 2014).
- MODIS land cover (MCD12C1 V061): NASA LP DAAC (Friedl and Sulla-Menashe, 2022).
- WRF source code: WRF v4.7.1 (https://github.com/wrf-model/WRF; Skamarock et al., 2019).

## Licence

Code: MIT (see `LICENSE`). Processed data: CC BY 4.0.

## Citation

See `CITATION.cff`. Please cite the Zenodo DOI and the associated manuscript.
