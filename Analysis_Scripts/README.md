# Analysis_Scripts

Python scripts that produce the figures from the processed data in `Processed_Data/`:

| Script | Purpose | Figure |
|---|---|---|
| `rainfall_analysis.py` | 11-year JJAS mean rainfall for the four experiments and differences from Default | Fig. 2 |
| `rainfall_pdf.py` | Monthly probability density functions of daily rainfall over the Aravalli region | Fig. 2 |
| `Bowen_ratio.py` | JJAS Bowen ratio (sensible / latent heat flux) and differences | Fig. 3, Supp. S2 |
| `cape_analysis.py` | MCAPE differences with paired t-test significance | Fig. 5 |
| `cin_analysis.py` | MCIN differences with paired t-test significance | Fig. 5 |
| `gravity_wave_analysis.py` | Extracts the variables needed for the gravity-wave diagnostics from WRF output | Supp. S6, S7 |

## Running the scripts

Run each script from the repository root. Inputs are read from relative paths:

- `data/rainfall/` – daily rainfall for each experiment (default_experiment, lowered_experiment, newdef_experiment, mixed_experiment)
- `data/bowen/` – JJAS latent and sensible heat flux files
- `data/cape_cin/` – year-wise JJAS mean MCAPE/MCIN files (2014–2024)
- `wrf_output/<year>_output/` – raw d02 WRF output (only for `gravity_wave_analysis.py`)
- `shapefiles/` – aravalli.shp, india_st.shp, Rivers.shp

The input data are archived separately (see the main README); download them and place them in these folders, or change the paths at the top of a script.
