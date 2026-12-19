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

## Licence

Code: MIT (see LICENSE).
