# -*- coding: utf-8 -*-
"""
HUC2/HUC4/HUC6 for each site from the WBD HU6 layer.
"""

import os
import pandas as pd
import geopandas as gpd

ScriptDir = os.path.dirname(os.path.abspath(__file__))
GitDir = os.path.dirname(ScriptDir)
RawDir = os.environ.get("NC_RAW_DIR", os.path.join(GitDir, "raw"))   # raw datasets
WBD = os.path.join(RawDir, "Downloaded", "WBD", "wbdhu6_a_us_september2021.gdb")
SitesCSV = os.path.join(GitDir, "results", "PreAct2026.csv")
OutCSV = os.path.join(GitDir, "data", "site_huc.csv")
NEAR_M = 1000        # m
Albers = "EPSG:5070"

hu6 = gpd.read_file(WBD, layer="WBDHU6")[["huc6", "name", "geometry"]].to_crs(Albers)
sites = pd.read_csv(SitesCSV, usecols=["SITE_NAME", "LATITUDE", "LONGITUDE"]).drop_duplicates("SITE_NAME")
pts = gpd.GeoDataFrame(sites, geometry=gpd.points_from_xy(sites.LONGITUDE, sites.LATITUDE), crs="EPSG:4326").to_crs(Albers)

j = gpd.sjoin(pts, hu6, how="left", predicate="within").drop(columns="index_right")
assert not j["SITE_NAME"].duplicated().any(), "a site fell in two HU6 polygons"
j["join_method"] = "within"
miss = j["huc6"].isna()
if miss.any():   # points outside the polygons: nearest
    near = gpd.sjoin_nearest(pts[miss.values], hu6, how="left", distance_col="nearest_m").drop(columns="index_right")
    near = near.drop_duplicates("SITE_NAME")
    j.loc[miss, ["huc6", "name"]] = near.set_index(near.index)[["huc6", "name"]].values
    j.loc[miss, "join_method"] = "nearest"

poly = hu6.set_index("huc6").geometry
j["dist_to_boundary_m"] = [pt.distance(poly[h].boundary) for pt, h in zip(j.geometry, j["huc6"])]
j["near_boundary"] = j["dist_to_boundary_m"] < NEAR_M
j["site_no"] = j["SITE_NAME"].str.replace("USGS", "", regex=False)
j["huc4"] = j["huc6"].str[:4]
j["huc2"] = j["huc6"].str[:2]
out = j[["SITE_NAME", "site_no", "LATITUDE", "LONGITUDE", "huc2", "huc4", "huc6", "name", "join_method",
         "dist_to_boundary_m", "near_boundary"]].rename(columns={"name": "huc6_name"})
out["dist_to_boundary_m"] = out["dist_to_boundary_m"].round(0)
out.to_csv(OutCSV, index=False)

print(f"{len(out)} sites -> {OutCSV}")
print(f"HUC2: {out.huc2.nunique()} units, HUC4: {out.huc4.nunique()}, HUC6: {out.huc6.nunique()}")
print(f"joined by 'nearest': {(out['join_method'] == 'nearest').sum()}; within {NEAR_M} m of an HU6 boundary: {out.near_boundary.sum()}")
print(out.huc2.value_counts().sort_index().to_string())
