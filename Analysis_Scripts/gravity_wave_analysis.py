"""
WRF Gravity Wave Output Processor
--------------------------------
Extract ONLY available variables:

U, V, W, T, P, PB, PH, PHB, XLAT, XLONG

(RHO removed)

One clean NetCDF file per year.
"""

import numpy as np
import xarray as xr
from netCDF4 import Dataset
import os
import glob
import warnings

warnings.filterwarnings("ignore")


# ==========================================================
# CLASS
# ==========================================================
class GravityWaveProcessor:

    def __init__(self, wrf_file_pattern, output_dir):

        self.files = sorted(glob.glob(wrf_file_pattern))

        if not self.files:
            raise ValueError("No WRF files found")

        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

        # RHO REMOVED
        self.req_vars = [
            "U", "V", "W",
            "T", "P", "PB",
            "PH", "PHB",
            "XLAT", "XLONG"
        ]

        print("=" * 60)
        print("WRF files found :", len(self.files))
        print("First file      :", self.files[0])
        print("=" * 60)

    # ------------------------------------------------------
    def _read_times(self, nc):

        if "Times" not in nc.variables:
            return []

        raw = nc.variables["Times"][:]

        out = []

        for row in raw:
            s = "".join(ch.decode() for ch in row)
            s = s.strip().replace("_", "T")
            out.append(np.datetime64(s))

        return out

    # ------------------------------------------------------
    def process(self, output_file):

        store = {v: [] for v in self.req_vars}

        time_out = []
        dx = None

        lat_saved = False
        lon_saved = False

        # ----------------------------------------------
        # READ FILES
        # ----------------------------------------------
        for f in self.files:

            print("Processing:", os.path.basename(f))

            with Dataset(f) as nc:

                time_out.extend(self._read_times(nc))

                if dx is None and hasattr(nc, "DX"):
                    dx = float(getattr(nc, "DX"))

                for v in self.req_vars:

                    if v not in nc.variables:
                        continue

                    arr = nc.variables[v][:].astype(np.float32)

                    if v == "XLAT":

                        if not lat_saved:
                            store[v].append(arr[0] if arr.ndim == 3 else arr)
                            lat_saved = True

                    elif v == "XLONG":

                        if not lon_saved:
                            store[v].append(arr[0] if arr.ndim == 3 else arr)
                            lon_saved = True

                    else:
                        store[v].append(arr)

        # ----------------------------------------------
        # CREATE DATASET
        # ----------------------------------------------
        ds = xr.Dataset()

        ds = ds.assign_coords(time=time_out)

        for v in self.req_vars:

            if len(store[v]) == 0:
                continue

            # static lat lon
            if v in ["XLAT", "XLONG"]:

                ds[v] = (
                    ["south_north", "west_east"],
                    store[v][0]
                )

            else:

                data = np.concatenate(store[v], axis=0)

                if v == "U":
                    dims = [
                        "time",
                        "bottom_top",
                        "south_north",
                        "west_east_stag"
                    ]

                elif v == "V":
                    dims = [
                        "time",
                        "bottom_top",
                        "south_north_stag",
                        "west_east"
                    ]

                elif v == "W":
                    dims = [
                        "time",
                        "bottom_top_stag",
                        "south_north",
                        "west_east"
                    ]

                elif v in ["PH", "PHB"]:
                    dims = [
                        "time",
                        "bottom_top_stag",
                        "south_north",
                        "west_east"
                    ]

                else:
                    dims = [
                        "time",
                        "bottom_top",
                        "south_north",
                        "west_east"
                    ]

                ds[v] = (dims, data)

        # ----------------------------------------------
        # GLOBAL ATTRIBUTES
        # ----------------------------------------------
        ds.attrs["title"] = "WRF Gravity Wave Variables"
        ds.attrs["source"] = "WRF-ARW"
        ds.attrs["history"] = str(np.datetime64("now"))

        if dx is not None:
            ds.attrs["DX"] = dx

        # ----------------------------------------------
        # SAVE
        # ----------------------------------------------
        out_path = os.path.join(self.output_dir, output_file)

        comp = dict(zlib=True, complevel=4)
        encoding = {v: comp for v in ds.data_vars}

        print("Saving file... please wait")

        ds.to_netcdf(out_path, encoding=encoding)

        print("=" * 60)
        print("Saved:", out_path)
        print("=" * 60)


# ==========================================================
# MAIN
# ==========================================================
if __name__ == "__main__":

    year = 2022

    processor = GravityWaveProcessor(

        wrf_file_pattern=f"/home/amya/aravalli/elevation_analysis/aravalli_jan/{year}_output/wrfout_d02_*",

        output_dir="/home/amya/aravalli/gravity_wave_files"
    )

    processor.process(
        f"gravity_wave_variables_{year}.nc"
    )
