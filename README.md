# Rainfall Sensitivity to Aravalli Orographic and Land-Surface Modification

Babji S. H., Amey Pathak, Ranjan Kumar, Raghu Murtugudde

WRF-ARW (v4.7.1) simulations of the June-September monsoon over the Aravalli Range, 2014-2024, with four experiments (Default, Lowered Orography, New Aravalli Definition, Mixed Forest) used to study the rainfall response to terrain and land-surface modification. Selected physics: Ferrier microphysics, Grell-Freitas cumulus, YSU boundary layer, Noah land surface, RRTMG radiation.

## Repository layout

```
├── README.md
├── WRF_Configuration/
│   ├── namelist.input
│   ├── namelist.wps
│   └── experiment_settings.csv
├── Physics_Sensitivity/
│   └── 37_experiments_evaluation.csv
├── Analysis_Scripts/
│   ├── rainfall_analysis.py
│   ├── surface_processes.py
│   ├── convective_diagnostics.py
│   └── gravity_wave_analysis.py
└── Processed_Data/
    ├── Rainfall/
    ├── Surface_Processes/
    ├── Atmospheric_Diagnostics/
    └── Convective_and_Gravity_Wave_Diagnostics/
```

## Data availability

Processed model output (JJAS 2014-2024, all four experiments) used to make the figures is archived on Zenodo:

Babji, S. H., Pathak, A., Kumar, R., & Murtugudde, R. (2026). *Rainfall Sensitivity to Aravalli Orographic and Land-Surface Modification: WRF configuration, processed data and analysis scripts* (Version v1.0) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.25021778

## Input datasets (third-party)

| Dataset | Used for | Access |
|---|---|---|
| NCEP FNL Operational Model Global Tropospheric Analyses (ds083.2, 1° x 1°, 6-hourly) | WRF initial and boundary conditions | NSF NCAR Research Data Archive, https://doi.org/10.5065/D6M043C6 |
| IMD 0.25° x 0.25° daily gridded rainfall (Pai et al., 2014) | Observed rainfall for model evaluation | India Meteorological Department, Pune, https://imdpune.gov.in/cmpg/Griddata/Rainfall_25_NetCDF.html |
| MODIS Land Cover Type, MCD12Q1 Version 6.1 | Land-cover modification (Mixed Forest experiment) | NASA LP DAAC, https://doi.org/10.5067/MODIS/MCD12Q1.061 |
| WRF Preprocessing System (WPS) static geographical data (default terrain and MODIS land use) | Static fields for all experiments | NCAR/MMM, https://www2.mmm.ucar.edu/wrf/users/download/get_sources_wps_geog.html |

## Model

WRF-ARW v4.7.1 (Skamarock et al., 2019), freely available at https://github.com/wrf-model/WRF.

## References

- Pai, D. S., Sridhar, L., Rajeevan, M., Sreejith, O. P., Satbhai, N. S., & Mukhopadhyay, B. (2014). Development of a new high spatial resolution (0.25° x 0.25°) long period (1901-2010) daily gridded rainfall data set over India and its comparison with existing data sets over the region. *Mausam*, 65(1), 1-18.
- Skamarock, W. C., et al. (2019). *A Description of the Advanced Research WRF Model Version 4* (NCAR/TN-556+STR). NCAR. https://doi.org/10.5065/1dfh-6p97

## Licence

Code: MIT (see LICENSE).
