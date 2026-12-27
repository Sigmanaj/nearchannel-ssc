# -*- coding: utf-8 -*-
"""
Created on Thu Apr 30 16:12:21 2026

"""

import pandas as pd
import os

GitDir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repository root

PPT = pd.read_csv(os.path.join(GitDir, "data", "PPTDF.csv"),index_col='SITE_NAME')
Elev1 = pd.read_csv(os.path.join(GitDir, "data", "ElevDF1.csv"),index_col='SITE_NAME')
Elev2 = pd.read_csv(os.path.join(GitDir, "data", "ElevDF2.csv"),index_col='SITE_NAME')
ET = pd.read_csv(os.path.join(GitDir, "data", "ETDF.csv"),index_col='SITE_NAME')
NDVI = pd.read_csv(os.path.join(GitDir, "data", "NDVIDF.csv"),index_col='SITE_NAME')
OldSoils = pd.read_csv(os.path.join(GitDir, "data", "OldSoilsDF.csv"),index_col='SITE_NAME')
Polaris = pd.read_csv(os.path.join(GitDir, "data", "PolarisDF.csv"),index_col='SITE_NAME')
Temp = pd.read_csv(os.path.join(GitDir, "data", "TempDF.csv"),index_col='SITE_NAME')
Tmax = pd.read_csv(os.path.join(GitDir, "data", "TmaxDF.csv"),index_col='SITE_NAME')
Tmin = pd.read_csv(os.path.join(GitDir, "data", "TminDF.csv"),index_col='SITE_NAME')
FloodEvent = pd.read_csv(os.path.join(GitDir, "data", "FloodEventDF.csv"),index_col='SITE_NAME')
FloodProb = pd.read_csv(os.path.join(GitDir, "data", "FloodProbDF.csv"),index_col='SITE_NAME')
FloodRecurr = pd.read_csv(os.path.join(GitDir, "data", "FloodRecurrDF.csv"),index_col='SITE_NAME')
DA = pd.read_csv(os.path.join(GitDir, "data", "DADF.csv"),index_col='SITE_NAME')
INT = pd.read_csv(os.path.join(GitDir, "data", "RainIntDF.csv"),index_col='SITE_NAME')
DAM = pd.read_csv(os.path.join(GitDir, "data", "DAMDF.csv"),index_col='SITE_NAME')


Elev2_cut = Elev2[Elev2["Elev_P001_B1000_avg"].notna()]
Elev_merge = pd.concat([Elev1,Elev2_cut],axis=0)

base_cols = [col for col in PPT.columns.to_list() if "PPT_" not in col]
dam_cols = [col for col in DAM.columns.to_list() if "DAM_" in col]
PPT_cols = [col for col in PPT.columns.to_list() if "PPT_" in col]
ET_cols = [col for col in ET.columns.to_list() if "ET_" in col]
NDVI_cols = [col for col in NDVI.columns.to_list() if "NDVI" in col]
OldSoils_cols = [col for col in OldSoils.columns.to_list() if "Soil_" in col]
Polaris_cols = [col for col in Polaris.columns.to_list() if "Polaris_" in col]
Temp_cols = [col for col in Temp.columns.to_list() if "Temp_" in col]
Tmax_cols = [col for col in Tmax.columns.to_list() if "Tmax_" in col]
Tmin_cols = [col for col in Tmin.columns.to_list() if "Tmin_" in col]
Elev_cols = [col for col in Elev_merge.columns.to_list() if "Elev_" in col]
FE_cols = [col for col in FloodEvent.columns.to_list() if "FloodEvent" in col]
FP_cols = [col for col in FloodProb.columns.to_list() if "FloodProb" in col]
FR_cols = [col for col in FloodRecurr.columns.to_list() if "FloodRecurr" in col]
INT_cols = [col for col in INT.columns.to_list() if "INT_" in col]


base_data = PPT[base_cols]
dam_data = DAM[dam_cols]
PPT_data = PPT[PPT_cols]
ET_data = ET[ET_cols]
NDVI_data = NDVI[NDVI_cols]
OldSoils_data = OldSoils[OldSoils_cols]
Polaris_data = Polaris[Polaris_cols]
Temp_data = Temp[Temp_cols]
Tmax_data = Tmax[Tmax_cols]
Tmin_data = Tmin[Tmin_cols]
Elev_data = Elev_merge[Elev_cols]
FE_data = FloodEvent[FE_cols]
FP_data = FloodProb[FP_cols]
FR_data = FloodRecurr[FR_cols]
INT_data = INT[INT_cols]

merged = pd.concat([base_data,dam_data,PPT_data,ET_data,NDVI_data,OldSoils_data,
                    Polaris_data,Temp_data,Tmax_data,Tmin_data,Elev_data,
                    FE_data,FP_data,FR_data,DA,INT_data],axis=1)

merged.to_csv(os.path.join(GitDir, "data", "Merged2026.csv"))