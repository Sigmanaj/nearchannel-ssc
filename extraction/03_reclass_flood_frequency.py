# -*- coding: utf-8 -*-
"""
Created on Tue May  5 22:20:08 2026
"""

import os
import numpy as np
import pandas as pd
import rasterio

GitDir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repository root
RawDir = os.environ.get("NC_RAW_DIR", os.path.join(GitDir, "raw"))   # raw datasets

# probability per year
Prob_reclass = {
    1: .001,
    2: .003,
    3: .03,
    4: .275,
    5: .50,
    6: .75,
    7: 1.00
}

# Recurrence interval (years)
Recurr_reclass = {
    1: 1000,
    2: 333,
    3: 25,
    4: 10,
    5: 5,
    6: .5,
    7: 0.167
}

# Events per year
Event_reclass = {
    1: 0.001,
    2: 0.003,
    3: 0.03,
    4: 0.275,
    5: 0.5,
    6: 3.0,
    7: 7.0
}

with rasterio.open(os.path.join(RawDir, "Soils", "FloodingFrequency250m.tif")) as src:
    data = src.read(1).astype(np.float32)
    profile = src.profile
    nodata = src.nodata
    
def reclassify(pixel):
    if pixel is None or np.isnan(pixel):
        return nodata
    return Event_reclass.get(pixel, nodata)

    
Reclass = np.vectorize(reclassify)(data)



profile.update(dtype=rasterio.float32, nodata=nodata)

with rasterio.open(
        os.path.join(RawDir, "Soils", "FloodingEvent250m.tif"),
        'w',
        **profile) as dst:
    dst.write(Reclass, 1)