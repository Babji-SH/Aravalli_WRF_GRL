"""
Extract the variables needed for the gravity-wave analysis from the
d02 WRF output and write one compressed NetCDF file per year.

Variables kept: U, V, W, T, P, PB, PH, PHB, XLAT, XLONG
"""

import glob
import os
import warnings

import numpy as np
import xarray as xr
from netCDF4 import Dataset

warnings.filterwarnings("ignore")

# dimension names for each variable (WRF staggering)
DIMS = {
    "U": ["time", "bottom_top", "south_north", "west_east_stag"],
    "V": ["time", "bottom_top", "south_north_stag", "west_east"],
    "W": ["time", "bottom_top_stag", "south_north", "west_east"],
    "PH": ["time", "bottom_top_stag", "south_north", "west_east"],
    "PHB": ["time", "bottom_top_stag", "south_north", "west_east"],
    "T": ["time", "bottom_top", "south_north", "west_east"],
    "P": ["time", "bottom_top", "south_north", "west_east"],
    "PB": ["time", "bottom_top", "south_north", "west_east"],
}


class GravityWaveProcessor:

    def __init__(self, wrf_file_pattern, output_dir):
        self.files = sorted(glob.glob(wrf_file_pattern))
        if not self.files:
            raise ValueError("No WRF files found for pattern: " + wrf_file_pattern)

        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

        self.req_vars = ["U", "V", "W", "T", "P", "PB", "PH", "PHB", "XLAT", "XLONG"]
        print(len(self.files), "WRF files found, first:", self.files[0])

    def _read_times(self, nc):
        if "Times" not in nc.variables:
            return []
        raw = nc.variables["Times"][:]
        times = []
        for row in raw:
            s = "".join(ch.decode() for ch in row).strip().replace("_", "T")
            times.append(np.datetime64(s))
        return times

    def process(self, output_file):
        store = {v: [] for v in self.req_vars}
        times = []
        dx = None

        for f in self.files:
            print("Reading", os.path.basename(f))
            with Dataset(f) as nc:
                times.extend(self._read_times(nc))

                if dx is None and hasattr(nc, "DX"):
                    dx = float(nc.DX)

                for v in self.req_vars:
                    if v not in nc.variables:
                        continue
                    arr = nc.variables[v][:].astype(np.float32)

                    # latitude/longitude are static, keep the first copy only
                    if v in ("XLAT", "XLONG"):
                        if not store[v]:
                            store[v].append(arr[0] if arr.ndim == 3 else arr)
                    else:
                        store[v].append(arr)

        ds = xr.Dataset()
        ds = ds.assign_coords(time=times)

        for v in self.req_vars:
            if not store[v]:
                continue
            if v in ("XLAT", "XLONG"):
                ds[v] = (["south_north", "west_east"], store[v][0])
            else:
                ds[v] = (DIMS[v], np.concatenate(store[v], axis=0))

        ds.attrs["title"] = "WRF variables for gravity-wave analysis"
        ds.attrs["source"] = "WRF-ARW"
        ds.attrs["history"] = str(np.datetime64("now"))
        if dx is not None:
            ds.attrs["DX"] = dx

        out_path = os.path.join(self.output_dir, output_file)
        comp = dict(zlib=True, complevel=4)
        ds.to_netcdf(out_path, encoding={v: comp for v in ds.data_vars})
        print("Saved", out_path)


if __name__ == "__main__":
    year = 2022

    processor = GravityWaveProcessor(
        wrf_file_pattern=f"wrf_output/{year}_output/wrfout_d02_*",
        output_dir="gravity_wave_files",
    )
    processor.process(f"gravity_wave_variables_{year}.nc")
