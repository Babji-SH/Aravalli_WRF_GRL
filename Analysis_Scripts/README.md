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

Note: input and shapefile paths at the top of each script are set for the authors' machines; edit them to point to the data in `Processed_Data/` before running.
