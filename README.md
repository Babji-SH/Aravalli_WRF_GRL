# Aravalli_WRF_GRL

Reproducibility package for:

**Numerical Weather Prediction-Based Modeling of Coupled Vegetation–Topography Effects on Precipitation over the Aravalli Range**
Submitted to *Geophysical Research Letters* (AGU).

- Authors: [Author list, affiliations]
- Archive DOI: [Zenodo DOI after release v1.0]

## Summary of the modelling setup

| Item | Setting |
|---|---|
| Model | WRF v4.7.1 |
| Simulation period | JJAS, 2014–2024 |
| Resolution | 27 km / 9 km (nested) |
| Boundary data | NCEP FNL |
| Observations | IMD gridded rainfall |
| Land use | MODIS |
| Physics (selected) | Microphysics: Morrison; Cumulus: Grell-Freitas (GF); PBL: YSU |
| Experiments | Default, Lowered Terrain, New Definition, Mixed Forest |

Experiment definitions: `WRF_Configuration/experiment_settings.csv`.
A 37-run physics sensitivity evaluation is in `Physics_Sensitivity/37_experiments_evaluation.csv`.

## Repository layout

| Folder | Contents |
|---|---|
| `WRF_Configuration/` | `namelist.input`, `namelist.wps`, experiment settings, domain information |
| `Physics_Sensitivity/` | Evaluation table of the 37 physics experiments and ranking statistics |
| `Analysis_Scripts/` | Python scripts, one sub-folder per figure |
| `Processed_Data/` | Processed NetCDF files used to make the figures (not raw `wrfout`) |
| `Figures/` | Final figures (main and supplementary) |

## Software

Python 3 with: `xarray`, `numpy`, `matplotlib`, `cartopy`, `wrf-python`, `geopandas`, `scipy`
(add `netCDF4` if needed). Record exact versions in `requirements.txt`.

## How to reproduce each figure

Run scripts from the repository root. Edit this table to match the actual script names.

| Figure | Script(s) | Input (Processed_Data/) | Output |
|---|---|---|---|
| Fig. 1 | `Analysis_Scripts/Figure1/...` | ... | `Figures/Figure1.png` |
| Fig. 2 | `Analysis_Scripts/Figure2/rainfall_pdf.py` | `Rainfall/` | `Figures/Figure2.png` |
| Fig. 3 | `Analysis_Scripts/Figure3/...` | `Bowen_Ratio/`, `Soil_Moisture/`, `ET/` | `Figures/Figure3.png` |
| Fig. 4 | `Analysis_Scripts/Figure4/...` | `CAPE/`, `MCIN/`, `Wind/` | `Figures/Figure4.png` |
| Fig. 5 | `Analysis_Scripts/Figure5/...` | `Gravity_Waves/`, `Wind/` | `Figures/Figure5.png` |
| Supplement | `Analysis_Scripts/Supplementary/` | `Processed_Data/Supplementary/` | `Figures/Supplementary/` |

## Data not included (cite original sources)

- Raw WRF output (`wrfout*`, several TB): available from the corresponding author on request; configuration files here allow re-running.
- NCEP FNL: NCEP/NCAR, Research Data Archive (cite per their DOI).
- IMD gridded rainfall: India Meteorological Department.
- MODIS land cover: NASA LP DAAC.
- WRF source code: Skamarock et al.; WRF v4.7.1 (https://github.com/wrf-model/WRF).

## Licence

Code: MIT (see `LICENSE`). Processed data and figures: CC BY 4.0.

## Citation

See `CITATION.cff`. Please cite the Zenodo DOI and the GRL paper.
