# Data

| File | In git | Source |
|---|---|---|
| `NC_dataset.csv` | no, download | HydroShare: [doi:10.4211/hs.ff550d5a764d49b5881845847469cf6b](https://doi.org/10.4211/hs.ff550d5a764d49b5881845847469cf6b). One row per gage (1,018 sites), 417 columns. Column definitions are in the HydroShare readme. This is the `P020_B5000` extraction (`ByPandB/P020_B5000.csv` in the extraction steps). |
| `basin_ppt.csv` | yes | `PPT_P100_B5000_avg`: PRISM 30-year normal precipitation (mm/yr) averaged over each gage's NLDI basin. Used for Fig. 3b and the precipitation baseline (Table S6). |
| `site_huc.csv` | yes | HUC2/HUC4/HUC6 for each site from the Watershed Boundary Dataset, written by `extraction/12_site_huc_wbd.py`. Used for the regional hold-outs. |

To download `NC_dataset.csv` from the command line, run from the repository root:

```
curl -L -o data/NC_dataset.csv "https://www.hydroshare.org/resource/ff550d5a764d49b5881845847469cf6b/data/contents/NC_dataset.csv"
```

The extraction steps also write their intermediate tables here (`*DF.csv`, `Merged2026.csv`, `ByPandB/`, `Shp_Out*.csv`, `NLDI_cache/`). Those are not tracked.
