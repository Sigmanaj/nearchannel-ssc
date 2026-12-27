# -*- coding: utf-8 -*-
"""
Created on Tue May  5 10:55:49 2026

"""

import pandas as pd
import os

GitDir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repository root


data = pd.read_csv(os.path.join(GitDir, "data", "Merged2026.csv"))

not_dam_cols = [col for col in data.columns.to_list() if "DAM_" not in col]
dam_cols = [col for col in data.columns.to_list() if "DAM_" in col]
dam_data = data[dam_cols]
data2 = data[not_dam_cols]
base_data = data2.loc[:, data2.columns.str.count('_') <= 2]
P_data = data2.loc[:, data2.columns.str.count('_') > 2]


P_cols = P_data.columns

unique_pb = (P_cols.str.extract(r'(P\d+_B\d+)')[0].dropna().unique()).tolist()

pb_dataframes = {}
os.makedirs(os.path.join(GitDir, "data", "ByPandB"), exist_ok=True)

for pb in unique_pb:
    pb_columns = [col for col in P_data.columns if pb in col]
    pb_df = P_data[pb_columns].copy()
    
    pb_df = pd.concat([base_data,dam_data,pb_df], axis=1)
    pb_dataframes[pb] = pb_df
    
    pb_df.to_csv(os.path.join(GitDir, "data", "ByPandB", f"{pb}.csv"),index=False)