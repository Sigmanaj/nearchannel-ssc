# -*- coding: utf-8 -*-
"""
Created on Tue May 19 14:08:48 2026

"""

import os
import re
import time
from pathlib import Path
import numpy as np
import pandas as pd
import xarray as xr
import rioxarray
import gc

GitDir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repository root
RawDir = os.environ.get("NC_RAW_DIR", os.path.join(GitDir, "raw"))   # raw datasets

# ============================================================
# INPUTS
# ============================================================

INPUT_DIR = os.path.join(RawDir, "CONUS404_daily_sum")
OUTPUT_DIR = os.path.join(RawDir, "CONUS404_tif3")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
# TIMER
# ============================================================

overall_start = time.time()

print("Starting precipitation processing...")
print(f"Input directory: {INPUT_DIR}")
print(f"Output directory: {OUTPUT_DIR}")

# ============================================================
# FIND FILES
# ============================================================

files = sorted(Path(INPUT_DIR).glob("wrfxtrm_d01_*"))

print(f"Found {len(files)} files")

if len(files) == 0:
    raise ValueError("No files found.")
    
    
# ============================================================
# DATE PARSER
# ============================================================
    
date_pattern = re.compile(r"(\d{4}-\d{2}-\d{2})")

times = []

for f in files:
    match = date_pattern.search(f.name)

    if not match:
        raise ValueError(f"Could not parse date from filename: {f.name}")

    times.append(pd.to_datetime(match.group(1)))

print("Dates parsed successfully.")

# ============================================================
# OPEN DATASET
# ============================================================

print("Opening datasets with xarray...")

open_start = time.time()

ds = xr.open_mfdataset(
    files,
    concat_dim="Time",
    combine="nested",
    parallel=True,
    engine="netcdf4",
    chunks={"Time": 365},
)

print(ds.chunks)

ds = ds.chunk({
    "Time": 365,
    "south_north": 256,
    "west_east": 256,
})

ds = ds[["RAINMAX", "RAINMEAN"]]

ds = ds.assign_coords(Time=("Time", times))

print(f"Datasets opened in {time.time() - open_start:.2f} seconds")

# ============================================================
# CRS + SPATIAL COORDINATES
# ============================================================

print("Building CRS and projected coordinates...")

# WRF Lambert Conformal Conic CRS
crs = (
    "+proj=lcc "
    "+lat_1=30 "
    "+lat_2=50 "
    "+lat_0=39.100006 "
    "+lon_0=-97.9 "
    "+datum=WGS84 "
    "+units=m "
    "+no_defs"
)

ds = ds.rio.write_crs(crs)

# ------------------------------------------------------------
# CREATE X/Y COORDINATES
# ------------------------------------------------------------

dx = float(ds.attrs["DX"])
dy = float(ds.attrs["DY"])

nx = ds.sizes["west_east"]
ny = ds.sizes["south_north"]

x = (np.arange(nx) - nx / 2) * dx
y = (np.arange(ny) - ny / 2) * dy

ds = ds.assign_coords({
    "west_east": x,
    "south_north": y
})

ds.rio.set_spatial_dims(
    x_dim="west_east",
    y_dim="south_north",
    inplace=True
)

print("CRS and coordinates assigned.") 

# ============================================================
# VARIABLES
# ============================================================

rainmax = ds["RAINMAX"]
rainmean = ds["RAINMEAN"]

SECONDS_PER_DAY = 86400.0
SECONDS_PER_HOUR = 3600.0
WET_THRESHOLD_DAY = 1.0     # mm/day
WET_THRESHOLD_HOUR = 2.5    # mm/hr

rainmean_mmday = rainmean * SECONDS_PER_DAY
rainmax_mmhr = rainmax * SECONDS_PER_HOUR

rainmean_wet = rainmean_mmday.where(rainmean_mmday > WET_THRESHOLD_DAY)
rainmax_wet = rainmax_mmhr.where(rainmax_mmhr > WET_THRESHOLD_HOUR)

wet = (rainmean_mmday > WET_THRESHOLD_DAY).astype("float32")
dry = (rainmean_mmday <= WET_THRESHOLD_DAY).astype("float32")
wet_prev = wet.shift(Time=1)
wet_following_wet = ((wet == 1) & (wet_prev == 1)).astype("float32")
valid = ~np.isnan(wet_prev)

# ============================================================
# CALCULATIONS
# ============================================================

calc_start = time.time()

print("Computing statistics...")   

# ------------------------------------------------------------
# Means
# ------------------------------------------------------------

rainmax_mean_all = rainmean_mmday.mean(dim="Time")

rainmean_mean_all = rainmean_mmday.mean(dim="Time")

rainmax_mean_wet = rainmax_wet.mean(dim="Time", skipna=True)

rainmean_mean_wet = rainmean_wet.mean(dim="Time", skipna=True)

wet_frequency = ((rainmean_mmday > WET_THRESHOLD_DAY).mean(dim="Time"))

wet_days_yearly = ((rainmean_mmday > WET_THRESHOLD_DAY).groupby("Time.year").sum(dim="Time"))

wet_days_per_year = wet_days_yearly.mean(dim="year")

rainmax_p90 = rainmax_wet.quantile(0.90, dim="Time", skipna=True)

rainmax_p95 = rainmax_wet.quantile(0.95, dim="Time", skipna=True)

rainmax_p99 = rainmax_wet.quantile(0.99, dim="Time", skipna=True)

rainmax_std_all = rainmax_mmhr.std(dim="Time")

rainmean_std_all = rainmean_mmday.std(dim="Time")

rainmax_std_wet = rainmax_wet.std(dim="Time", skipna=True)

rainmean_std_wet = rainmean_wet.std(dim="Time", skipna=True)

freq_gt_5mmday = ((rainmean_mmday > 5).mean(dim="Time"))

freq_gt_10mmday = ((rainmean_mmday > 10).mean(dim="Time"))

freq_gt_25mmday = ((rainmean_mmday > 25).mean(dim="Time"))

freq_gt_025mmhr = ((rainmax_mmhr > 2.5).mean(dim="Time"))

freq_gt_05mmhr = ((rainmax_mmhr > 5).mean(dim="Time"))

freq_gt_10mmhr = ((rainmax_mmhr > 10).mean(dim="Time"))

freq_gt_15mmhr = ((rainmax_mmhr > 15).mean(dim="Time"))

freq_gt_20mmhr = ((rainmax_mmhr > 20).mean(dim="Time"))

freq_gt_25mmhr = ((rainmax_mmhr > 25).mean(dim="Time"))

persistence = xr.where(
    wet_prev.where(valid).sum(dim="Time") > 0,
    wet_following_wet.where(valid).sum(dim="Time")
    /
    wet_prev.where(valid).sum(dim="Time"),
    np.nan
)

# ------------------------------------------------------------
# ANNUAL VARIABILITY
# ------------------------------------------------------------
# mm/year

annual_total = (
    rainmean_mmday
    .groupby("Time.year")
    .sum(dim="Time")
)

annual_total_std = annual_total.std(dim="year")

annual_total_mean = annual_total.mean(dim="year")

annual_total_cv = xr.where(
    annual_total_mean > 0,
    annual_total_std / annual_total_mean,
    np.nan
)


rolling_7day_wetness = (
    rainmean_mmday
    .rolling(Time=7)
    .sum()
    .mean(dim="Time")
)


# ------------------------------------------------------------
# FLASHINESS
# ------------------------------------------------------------
# extreme intensity / mean wet rainfall (dimensionless)

flashiness = xr.where(
    rainmean_mean_wet > 0,
    rainmax_p99 / rainmean_mean_wet,
    np.nan
)

# ------------------------------------------------------------
# COEFFICIENT OF VARIATION
# ------------------------------------------------------------

# daily rainfall

rainmean_cv = xr.where(
    rainmean_mean_all > 0,
    rainmean_std_all / rainmean_mean_all,
    np.nan
)

# maximum intensity

rainmax_cv = xr.where(
    rainmax_mean_all > 0,
    rainmax_std_all / rainmax_mean_all,
    np.nan
)

print(f"Calculations complete in {time.time() - calc_start:.2f} seconds")

# ============================================================
# EXPORT FUNCTION
# ============================================================

def export_data(dataarray, output_path):
    """
    Export DataArray to GeoTIFF.
    """

    print(f"Writing: {output_path}")

    start = time.time()

    dataarray = dataarray.squeeze()
    
    if "x" not in dataarray.dims or "y" not in dataarray.dims:
        dataarray = dataarray.rename({"south_north": "y", "west_east": "x"})
    
    if not dataarray.rio.crs:
        dataarray.rio.write_crs(crs, inplace=True)

    dataarray.rio.to_raster(
        output_path,
        compress="LZW",
        tiled=True,
        dtype="float32"
    )

    print(f"Finished in {time.time() - start:.2f} seconds")
    
# ============================================================
# EXPORT OUTPUTS
# ============================================================

export_data(
    rainmax_mean_all,
    os.path.join(OUTPUT_DIR, "RAINMAX_mean_all.tif")
)

export_data(
    rainmean_mean_all,
    os.path.join(OUTPUT_DIR, "RAINMEAN_mean_all.tif")
)

export_data(
    rainmax_mean_wet,
    os.path.join(OUTPUT_DIR, "RAINMAX_mean_wet.tif")
)

del rainmax_mean_wet
gc.collect()

export_data(
    rainmean_mean_wet,
    os.path.join(OUTPUT_DIR, "RAINMEAN_mean_wet.tif")
)

export_data(
    wet_frequency,
    os.path.join(OUTPUT_DIR, "wet_frequency.tif")
)

export_data(
    wet_days_per_year,
    os.path.join(OUTPUT_DIR, "wet_days_per_year.tif")
)

del wet_frequency
gc.collect()
del wet_days_per_year
gc.collect()

export_data(
    rainmax_p90,
    os.path.join(OUTPUT_DIR, "RAINMAX_p90_mmhr.tif")
)

del rainmax_p90
gc.collect()

export_data(
    rainmax_p95,
    os.path.join(OUTPUT_DIR, "RAINMAX_p95_mmhr.tif")
)

del rainmax_p95
gc.collect()

export_data(
    rainmax_p99,
    os.path.join(OUTPUT_DIR, "RAINMAX_p99_mmhr.tif")
)

export_data(
    rainmax_std_all,
    os.path.join(OUTPUT_DIR, "RAINMAX_std_all_mmhr.tif")
)

export_data(
    rainmean_std_all,
    os.path.join(OUTPUT_DIR, "RAINMEAN_std_all_mmday.tif")
)

export_data(
    rainmax_std_wet,
    os.path.join(OUTPUT_DIR, "RAINMAX_std_wet_mmhr.tif")
)

del rainmax_std_wet
gc.collect()

export_data(
    rainmean_std_wet,
    os.path.join(OUTPUT_DIR, "RAINMEAN_std_wet_mmday.tif")
)

del rainmean_std_wet
gc.collect()

export_data(
    freq_gt_5mmday,
    os.path.join(OUTPUT_DIR, "RAINMEAN_freq_gt_5mmday.tif")
)

del freq_gt_5mmday
gc.collect()

export_data(
    freq_gt_10mmday,
    os.path.join(OUTPUT_DIR, "RAINMEAN_freq_gt_10mmday.tif")
)

del freq_gt_10mmday
gc.collect()

export_data(
    freq_gt_25mmday,
    os.path.join(OUTPUT_DIR, "RAINMEAN_freq_gt_25mmday.tif")
)

del freq_gt_25mmday
gc.collect()

export_data(
    freq_gt_025mmhr,
    os.path.join(OUTPUT_DIR, "RAINMAX_freq_gt_025mmhr.tif")
)

del freq_gt_025mmhr
gc.collect()

export_data(
    freq_gt_05mmhr,
    os.path.join(OUTPUT_DIR, "RAINMAX_freq_gt_05mmhr.tif")
)

del freq_gt_05mmhr
gc.collect()

export_data(
    freq_gt_10mmhr,
    os.path.join(OUTPUT_DIR, "RAINMAX_freq_gt_10mmhr.tif")
)

del freq_gt_10mmhr
gc.collect()

export_data(
    freq_gt_15mmhr,
    os.path.join(OUTPUT_DIR, "RAINMAX_freq_gt_15mmhr.tif")
)

del freq_gt_15mmhr
gc.collect()

export_data(
    freq_gt_20mmhr,
    os.path.join(OUTPUT_DIR, "RAINMAX_freq_gt_20mmhr.tif")
)

del freq_gt_20mmhr
gc.collect()

export_data(
    freq_gt_25mmhr,
    os.path.join(OUTPUT_DIR, "RAINMAX_freq_gt_25mmhr.tif")
)

del freq_gt_25mmhr
gc.collect()

export_data(
    persistence,
    os.path.join(OUTPUT_DIR, "wetday_persistence.tif")
)

del persistence
gc.collect()

export_data(
    annual_total_std,
    os.path.join(OUTPUT_DIR, "annual_total_std_mmyear.tif")
)

export_data(
    annual_total_cv,
    os.path.join(OUTPUT_DIR, "annual_total_cv.tif")
)

del annual_total_cv
gc.collect()
del annual_total_std
gc.collect()

rolling_7day_wetness

export_data(
    rolling_7day_wetness,
    os.path.join(OUTPUT_DIR, "Rolling_7d_wetness.tif")
)

del rolling_7day_wetness
gc.collect()

export_data(
    flashiness,
    os.path.join(OUTPUT_DIR, "flashiness.tif")
)

del flashiness
gc.collect()
del rainmax_p99
gc.collect()
del rainmean_mean_wet
gc.collect()

export_data(
    rainmean_cv,
    os.path.join(OUTPUT_DIR, "RAINMEAN_cv.tif")
)

del rainmean_cv
gc.collect()
del rainmean_mean_all
gc.collect()
del rainmean_std_all
gc.collect()

export_data(
    rainmax_cv,
    os.path.join(OUTPUT_DIR, "RAINMAX_cv.tif")
)

del rainmax_cv
gc.collect()
del rainmax_mean_all
gc.collect()
del rainmax_std_all
gc.collect()

# ============================================================
# COMPLETE
# ============================================================

print("======================================")
print("PROCESSING COMPLETE")
print(f"Total runtime: {time.time() - overall_start:.2f} seconds")
print("======================================")


