# Near-channel controls on suspended sediment concentration

Code for **Sigman, A., & Phillips, C. (2026). Exploring climatic, soil, and topographic controls on continental patterns in suspended sediment concentration. *Water Resources Research*.** [doi:10.1029/2025WR041787](https://doi.org/10.1029/2025WR041787)

The study links the long-term geometric mean suspended sediment concentration (SSC) at 1,007 USGS gages across the continental US to climate, soil, and topographic attributes of the land next to the channel. Attributes are extracted from a near-channel corridor (the lower 20% of the mainstem upstream of each gage, buffered 5 km on each side), screened by backward selection, and combined into an eight-variable power law (Eq. 1) fitted in log space. The analysis then tests that model with cross-validation, regional hold-outs, and spatial autocorrelation checks.

<img src="docs/site_map.jpg" alt="Map of 1,007 USGS suspended sediment sites across the continental US, shaded by geometric mean concentration" width="700">

*Geometric mean SSC at the 1,007 sites (Fig. 1 of the paper, made by `analysis/05_NC_maps.ipynb`).*

## Selected figures

<img src="docs/extraction_example.jpg" alt="Basin of USGS gage 09328500 with the near-channel extraction area and four data layers" width="600">

*Near-channel extraction for USGS 09328500 (San Rafael River near Green River, UT): the lower 20% of the mainstem, buffered 5 km on each side, with four of the data layers (Fig. 2, `05_NC_maps.ipynb`).*

<img src="docs/near_channel_controls.jpg" alt="SSC against six near-channel variables with binned medians and power-law fits" width="700">

*SSC against six of the Eq. 1 variables. Red squares are medians of bins with more than 20 sites; the dashed line is the power-law fit to them (Fig. 5, `03_NC_figures.ipynb`).*

<img src="docs/predicted_vs_observed.jpg" alt="Observed against predicted SSC with binned medians and the observed spread per bin" width="600">

*Observed against Eq. 1 predicted SSC, with binned medians and the observed spread in each bin (Fig. 6, `03_NC_figures.ipynb`).*

<img src="docs/pca_3d.gif" alt="Rotating 3D plot of the first three principal components of the eight Eq. 1 variables, sites colored by SSC" width="520">

*First three principal components of the eight Eq. 1 variables (ln, standardized), with sites colored by SSC on the same scale as the other figures (`03_NC_figures.ipynb`).*

## Repository layout

```
nearchannel-ssc/
├── analysis/                  Reproduce the paper: run these in order
│   ├── 01_NC_predictions.ipynb    variable selection, Eq. 1, predictions
│   ├── 02_NC_CV.ipynb             cross-validation and SI tables
│   ├── 03_NC_figures.ipynb        Figs. 3–6, 3D PCA animation
│   ├── 04_NC_point_to_basin.ipynb point-to-basin comparison (SI)
│   ├── 05_NC_maps.ipynb           Figs. 1, 2, 7
│   └── nc_maps.py                 shared map style
│
├── extraction/                How the dataset was built (needs the raw data)
│   └── 01_to_lower48.py … 12_site_huc_wbd.py
│
├── data/                      Inputs
│   ├── NC_dataset.csv             download from HydroShare (not in git)
│   ├── basin_ppt.csv              basin-average precipitation
│   └── site_huc.csv               HUC codes for the regional splits
│
├── results/                   SI tables written by the notebooks
│   └── README.md                  column definitions for every table
│
├── figures/                   Figures written by the notebooks (not in git)
└── docs/                      Images for this README
```

Details for each step are in the two sections below: [Reproducing the results](#reproducing-the-results) covers `analysis/`, and [Building the dataset](#building-the-dataset-extraction) covers `extraction/`.

## Reproducing the results

1. Create the environment:

   ```
   conda env create -f environment.yml
   conda activate nearchannel
   ```

2. Download `NC_dataset.csv` from HydroShare into `data/` (see [data/README.md](data/README.md)):
   [Near-Channel Geospatial Attributes and Suspended Sediment Concentration Dataset for USGS Gages Across CONUS](https://doi.org/10.4211/hs.ff550d5a764d49b5881845847469cf6b)

3. Run the notebooks in `analysis/` in order, from that folder:

| Notebook | What it does | Writes |
|---|---|---|
| `01_NC_predictions.ipynb` | Preprocessing (1,018 → 1,007 sites), backward variable selection, Eq. 1, predictions, PCA, residual diagnostics, Moran's I | `results/PreAct2026.csv` (predictions), coefficient and Moran's I tables |
| `02_NC_CV.ipynb` | 70/30 split and 5-fold cross-validation, baselines, selection leakage and stability, regional hold-outs, extraction-area comparison | Cross-validation tables (see `results/README.md`) |
| `03_NC_figures.ipynb` | Figures 3–6, the SI PCA figure, and the 3D PCA animation | `figures/` |
| `04_NC_point_to_basin.ipynb` | How attributes change from the gage point to the whole basin (SI) | `figures/` |
| `05_NC_maps.ipynb` | Maps: Figs. 1, 2, and 7 (shared style in `nc_maps.py`) | `figures/` |

Notebooks 01–03 run from the HydroShare file plus the two small inputs in `data/`, and reproduce the tables in `results/` exactly. The notebooks are saved with their outputs, so the figures and printed results can be read on GitHub without running anything.

Two parts need the full set of extractions, which is not distributed: the extraction-area comparison in `02_NC_CV.ipynb` (Table S2) and `04_NC_point_to_basin.ipynb`. The maps in `05_NC_maps.ipynb` also need the raw rasters (elevation, land cover, soils, CONUS404). Their saved outputs show the results.

## Building the dataset (`extraction/`)

These scripts are the record of how `NC_dataset.csv` was built. Rerunning them requires downloading the raw datasets (large national rasters and the hourly CONUS404 record) and pointing the `NC_RAW_DIR` environment variable at them; by default the scripts look in `raw/` at the repository root. Intermediate tables are written to `data/`.

| Step | Script | What it does |
|---|---|---|
| 01 | `01_to_lower48.py` | Keeps sites with continuous SSC records in the lower 48 states (1,272 → 1,097) |
| 02 | `02_NC_shapefile_extraction.ipynb` | Traces each gage's basin and mainstem with the USGS NLDI service and builds the near-channel polygons for every distance (P) and buffer (B) |
| 03 | `03_reclass_flood_frequency.py` | Converts SSURGO flooding-frequency classes to events per year, probability, and recurrence interval |
| 04–06 | `04_unzip_conus404.py`, `05_extract_rain_intensity.py`, `06_conus404_summation.py` | Summarizes hourly CONUS404 precipitation (October 1989 – September 2020) into wet-day frequency and intensity rasters |
| 07 | `07_NC_data_extraction.ipynb` | Zonal statistics of every raster dataset within each near-channel polygon |
| 08 | `08_NC_dams.ipynb` | Nearest upstream dam from the National Inventory of Dams |
| 09–10 | `09_merging_extracted.py`, `10_splitting_pb.py` | Merges the extracted tables and splits them by extraction area (`P020_B5000` is `NC_dataset.csv`) |
| 11 | `11_site_chain.py` | Site-count chain and excluded-site list (Table S1) |
| 12 | `12_site_huc_wbd.py` | HUC2/HUC4/HUC6 for each site from the national WBD (`data/site_huc.csv`) |

The NLDI requests accept an optional USGS API key, read from the `API_USGS_PAT` environment variable.

Raw data sources: USGS NWIS (SSC records), USGS NLDI and NHDPlus (basins and flowlines), PRISM 30-year normals, CONUS404, the Global Aridity Index and PET database, LANDFIRE/3DEP elevation, AVHRR NDVI, NLCD, gNATSGO/SSURGO, POLARIS, the National Inventory of Dams, and the Watershed Boundary Dataset. The paper's data availability statement and the HydroShare readme give the versions used.

## Citation

If you use this code, please cite the paper above. The dataset is cited separately:

Sigman, A. (2026). Near-Channel Geospatial Attributes and Suspended Sediment Concentration Dataset for USGS Gages Across CONUS. HydroShare. https://doi.org/10.4211/hs.ff550d5a764d49b5881845847469cf6b

## License

Code: MIT (see [LICENSE](LICENSE)). The tables in `data/` and `results/`: CC BY 4.0. The HydroShare dataset is also CC BY 4.0.
