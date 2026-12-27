# -*- coding: utf-8 -*-
"""
Created on Thu May 14 14:12:29 2026

"""

import os
import shutil
import subprocess
from datetime import datetime
import numpy as np
import time

GitDir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repository root
RawDir = os.environ.get("NC_RAW_DIR", os.path.join(GitDir, "raw"))   # raw datasets

TarFolder = os.path.join(RawDir, "CONUS404_tar")
OutFolder = os.path.join(RawDir, "CONUS404")
seven_zip = shutil.which("7z")

os.makedirs(OutFolder, exist_ok=True)

months = np.arange(1,13)
years = np.arange(1990,2021)
ValidStrings = ["198910", "198911", "198912"]

for year in years:
    for month in months:
        ValidStrings.append(f"{year}{month:02}")
        
ValidStrings = ValidStrings[:-3]

def CheckLoop(tar_folder, out_folder, validstr):
    wait_count = 0

    while wait_count < 10:
        files = os.listdir(tar_folder)
        missing = []
        for s in validstr:
            if not any(s in f for f in files):
                missing.append(s)
        
        if len(missing) == 0:
            print("All files exist.")
            ExtractFiles(tar_folder, out_folder)
            return
        else:
            print(len(missing))
            time.sleep(3600)
            wait_count+=1

    raise TimeoutError("Not all required files arrived in time.")


def ExtractFiles(tar_folder, out_folder):
    print(datetime.now())
    for file in os.listdir(tar_folder):
        if file.endswith(".tar"):
            tar_path = os.path.join(tar_folder, file)
    
            print(f"Extracting {file}")
    
            subprocess.run([
                seven_zip,
                "e",
                tar_path,
                f"-o{out_folder}",
                "-y",
                "-aou"
            ])
    
    
    print(datetime.now())
    
    
CheckLoop(TarFolder,OutFolder,ValidStrings)