# -*- coding: utf-8 -*-
"""
Created on Fri May 15 17:13:30 2026

"""

import os
import glob
import xarray as xr

xr.set_options(keep_attrs=True)

GitDir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repository root
RawDir = os.environ.get("NC_RAW_DIR", os.path.join(GitDir, "raw"))   # raw datasets

NC_in_dir = os.path.join(RawDir, "CONUS404")
NC_out_dir = os.path.join(RawDir, "CONUS404_daily_sum")

os.makedirs(NC_out_dir, exist_ok=True)

nc_files = glob.glob(os.path.join(NC_in_dir, "*"))

for FileDir in nc_files:

    print(f"Processing: {os.path.basename(FileDir)}")

    Data = xr.open_dataset(FileDir, engine='netcdf4')

    vars_to_keep = [
        'RAINCVMAX',
        'RAINNCVMAX',
        'RAINCVMEAN',
        'RAINNCVMEAN'
    ]

    ds_subset = Data[vars_to_keep]

    # Convective + non-convective rain
    ds_subset['RAINMAX'] = (
        ds_subset['RAINCVMAX'] +
        ds_subset['RAINNCVMAX']
    )

    ds_subset['RAINMEAN'] = (
        ds_subset['RAINCVMEAN'] +
        ds_subset['RAINNCVMEAN']
    )

    ds_final = ds_subset.drop_vars(vars_to_keep)
    
    ds_final.attrs = Data.attrs.copy()

    ds_final['RAINMAX'].attrs['long_name'] = 'Rain Maximum'
    ds_final['RAINMEAN'].attrs['long_name'] = 'Rain Mean'

    out_name = os.path.basename(FileDir)
    out_path = os.path.join(NC_out_dir, out_name)

    encoding = {
        'RAINMAX': {'zlib': True, 'complevel': 4},
        'RAINMEAN': {'zlib': True, 'complevel': 4}
    }

    ds_final.to_netcdf(out_path, encoding=encoding)

    Data.close()
    ds_final.close()

    print(f"Saved: {out_path}")

print("Finished processing all files.")