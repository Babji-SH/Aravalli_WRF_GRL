# Reproducibility Package: Aravalli_WRF_GRL

Reproducibility package for:

**Numerical Weather Prediction-Based Modeling of Coupled Vegetation–Topography Effects on Precipitation over the Aravalli Range**
Submitted to *Geophysical Research Letters* (AGU).

- Authors: Babji S. H., Amey Pathak, Ranjan Kumar, Raghu Murtugudde
- Archive DOI: [Zenodo DOI after release v1.0]

## Summary of the modelling setup

| Item | Setting |
|---|---|
| Model | WRF-ARW v4.7.1, two-way nested (d01 27 km, 136 × 159; d02 9 km, 223 × 226), Mercator, centred 26.5°N 74.58°E, 35 vertical levels |
| Simulation period | JJAS, 2014–2024 |
| Boundary data | NCEP FNL (1°, 6-hourly) |
| Observations | IMD gridded rainfall (0.25°) |
| Land use | MODIS MCD12C1 |
| Selected physics | Microphysics: Ferrier; Cumulus: Grell-Freitas; PBL: YSU (Noah LSM, RRTMG radiation) |
| Physics sensitivity | 37 combinations of microphysics, cumulus and PBL schemes evaluated against IMD |
| Experiments | Default, Lowered Orography (−100 m), New Aravalli Definition, Mixed Forest |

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
│   ├── surface_flux_analysis.py
│   ├── circulation_analysis.py
│   ├── cape_mcin_analysis.py
│   └── gravity_wave_analysis.py
└── Processed_Data/
    ├── Figure2_Rainfall/
    ├── Figure3_Surface_Processes/
    ├── Figure4_Atmospheric_Diagnostics/
    ├── Figure5_Convective_Diagnostics/
    └── Supplementary_Figures/
```

`LICENSE` and `CITATION.cff` are also in the repository root.

- `WRF_Configuration/`: WRF/WPS namelists and the definition of the four experiments (`experiment_settings.csv`).
- `Physics_Sensitivity/`: evaluation statistics (Bias, RMSE, MAE, R) of the 37 physics experiments.
- `Analysis_Scripts/`: Python scripts that produce the figures from the processed data.
- `Processed_Data/`: processed NetCDF files used for each figure (raw `wrfout` files are not included).

## Software

Python 3 with: `xarray`, `numpy`, `matplotlib`, `cartopy`, `wrf-python`, `geopandas`, `scipy`.

## How to reproduce each figure

Run each script from the repository root; it reads the listed processed data.

| Figure | Content | Script | Input data |
|---|---|---|---|
| Fig. 1 | Domains, topography, experiments, conceptual framework | (schematic) | — |
| Fig. 2 | Mean JJAS rainfall, differences, daily rainfall PDFs | `Analysis_Scripts/rainfall_analysis.py` | `Processed_Data/Figure2_Rainfall/` |
| Fig. 3 | Bowen ratio, evapotranspiration, soil moisture differences | `Analysis_Scripts/surface_flux_analysis.py` | `Processed_Data/Figure3_Surface_Processes/` |
| Fig. 4 | 850-hPa circulation, 700-hPa vertical motion, moisture-flux convergence, rainfall | `Analysis_Scripts/circulation_analysis.py` | `Processed_Data/Figure4_Atmospheric_Diagnostics/` |
| Fig. 5 | MCAPE and MCIN differences | `Analysis_Scripts/cape_mcin_analysis.py` | `Processed_Data/Figure5_Convective_Diagnostics/` |
| Supp. Figs. | Physics evaluation, all-experiment Bowen ratio, year-wise and leave-one-year-out rainfall, significance, gravity-wave diagnostics (S6–S7) | as applicable, incl. `Analysis_Scripts/gravity_wave_analysis.py` | `Processed_Data/Supplementary_Figures/` |

(Update this table if script-to-figure assignments differ.)

## Data not included (cite original sources)

- Raw WRF output (`wrfout*`, several TB): available from the corresponding author on request; the configuration files here allow re-running.
- NCEP FNL: NCEP/NCAR, Research Data Archive.
- IMD gridded rainfall: India Meteorological Department.
- MODIS land cover (MCD12C1 V061): NASA LP DAAC.
- WRF source code: WRF v4.7.1 (https://github.com/wrf-model/WRF).

## Licence

Code: MIT (see `LICENSE`). Processed data: CC BY 4.0.

## Citation

See `CITATION.cff`. Please cite the Zenodo DOI and the GRL paper.
