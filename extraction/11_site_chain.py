# -*- coding: utf-8 -*-
"""
Site-count chain (Table S1) and the list of excluded sites.
"""

import os
import csv
import zipfile
import xml.etree.ElementTree as ET
import pandas as pd

ScriptDir = os.path.dirname(os.path.abspath(__file__))
GitDir = os.path.dirname(ScriptDir)
RawDir = os.environ.get("NC_RAW_DIR", os.path.join(GitDir, "raw"))   # raw datasets
Ex = os.path.join(GitDir, "data")
Out = os.path.join(GitDir, "results")
csv.field_size_limit(2 ** 31 - 1)


def read_xlsx_sheet(path, sheet_file="xl/worksheets/sheet1.xml"):
    """Read the first sheet of an .xlsx file as text."""
    m = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(path)
    shared = [''.join(t.text or '' for t in si.iter(m + 't')) for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    rows = []
    for r in ET.fromstring(z.read(sheet_file)).iter(m + 'row'):
        vals = {}
        for c in r.findall(m + 'c'):
            v = c.find(m + 'v')
            col = ''.join(ch for ch in c.get('r') if ch.isalpha())
            vals[col] = (shared[int(v.text)] if c.get('t') == 's' else v.text) if v is not None else None
        rows.append(vals)
    return pd.DataFrame(rows[1:]).rename(columns=rows[0])


# 1,272: source table
src = read_xlsx_sheet(os.path.join(RawDir, "Average SSC data.xlsx"))
for k in ("LATITUDE", "LONGITUDE", "ln_ssc_mean"):
    src[k] = pd.to_numeric(src[k])
sites = src[["SITE_NAME", "LATITUDE", "LONGITUDE"]].copy()
sites["step"], sites["reason"] = pd.NA, pd.NA

def drop(mask, step, reason):
    m = mask & sites["step"].isna()
    sites.loc[m, "step"], sites.loc[m, "reason"] = step, reason

# 1,148 and 1,097
drop(src["ln_ssc_mean"] == 0, "1,272 -> 1,148", "sporadic/discontinuous record (ln_ssc_mean coded 0)")
drop(~((src["LONGITUDE"] > -125) & (src["LATITUDE"] > 24)), "1,148 -> 1,097", "outside CONUS (Alaska, Hawaii, Puerto Rico)")
l48 = pd.read_csv(os.path.join(GitDir, "data", "Avg_SSC_l48.txt"), usecols=["SITE_NAME"])
assert set(sites.loc[sites["step"].isna(), "SITE_NAME"]) == set(l48["SITE_NAME"]), "does not reproduce Avg_SSC_l48.txt"

# 1,018: extraction
pb = pd.read_csv(os.path.join(Ex, "ByPandB", "P020_B5000.csv"), usecols=["SITE_NAME"])
log = None
for f in ("Shp_Out1.csv", "Shp_Out2.csv"):
    d = pd.read_csv(os.path.join(Ex, f), usecols=["SITE_NAME", "Status", "Length", "PercError_P020"], engine="python").set_index("SITE_NAME")
    log = d if log is None else d.combine_first(log)
not_extracted = sites["step"].isna() & ~sites["SITE_NAME"].isin(pb["SITE_NAME"])
for i in sites.index[not_extracted]:
    r = log.loc[sites.at[i, "SITE_NAME"]]
    if pd.notna(r["Status"]) and float(r["Status"]) != 200:
        reason = f"NLDI could not trace the mainstem (HTTP {int(float(r['Status']))})"
    elif pd.notna(r["Length"]) and float(r["Length"]) < 5:
        reason = "mainstem shorter than 5 km"
    elif r["PercError_P020"] == 1:
        reason = "20% of the mainstem is shorter than its first flowline segment"
    else:
        reason = "extraction incomplete"
    sites.at[i, "step"], sites.at[i, "reason"] = "1,097 -> 1,018", reason

# 1,007: missing extracted values
model = pd.read_csv(os.path.join(GitDir, "results", "PreAct2026.csv"), usecols=["SITE_NAME"])
drop(~sites["SITE_NAME"].isin(model["SITE_NAME"]), "1,018 -> 1,007", "missing soil data in the near-channel extraction")
assert sites["step"].isna().sum() == 1007

ORDER = ["1,272 -> 1,148", "1,148 -> 1,097", "1,097 -> 1,018", "1,018 -> 1,007"]
excluded = sites[sites["step"].notna()].copy()
excluded["step"] = pd.Categorical(excluded["step"], ORDER, ordered=True)
excluded = excluded.sort_values(["step", "reason", "SITE_NAME"])
excluded.to_csv(os.path.join(Out, "sites_excluded.csv"), index=False)
steps = [("Source table (Average SSC data.xlsx)", 1272)]
n = 1272
for step, g in excluded.groupby("step", observed=True):
    for reason, gg in g.groupby("reason"):
        steps.append((f"  removed: {reason}", -len(gg)))
    n -= len(g)
    steps.append((f"Remaining after {step}", n))
chain = pd.DataFrame(steps, columns=["stage", "n"])
chain.to_csv(os.path.join(Out, "TableS1_site_chain.csv"), index=False)
print(chain.to_string(index=False))
print(f"{len(excluded)} excluded sites -> {os.path.join(Out, 'sites_excluded.csv')}")
