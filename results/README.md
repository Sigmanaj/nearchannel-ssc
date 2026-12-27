# Result tables (Supporting Information)

The CSVs in this folder are written by the notebooks in `analysis/` (and by `extraction/11_site_chain.py`). Rerunning a notebook overwrites its table. Cell numbers in brackets (e.g. `01_NC_predictions` [37]) are the execution counts saved in the notebooks.

| File | Written by | SI table |
|---|---|---|
| `TableS1_site_chain.csv` | `extraction/11_site_chain.py` | Table S1 (site counts) |
| `sites_excluded.csv` | `extraction/11_site_chain.py` | SI list of the 265 excluded sites |
| `TableS2_extraction_area.csv` | `02_NC_CV`, "Extraction distance and buffer" section | Table S2 |
| `TableS3_selection.csv` | `02_NC_CV`, "Selection leakage and stability" section | Table S3, part 1 |
| `TableS3_selection_frequency.csv` | `02_NC_CV`, same section | Table S3, part 2 |
| `TableS3_regional_selection_runs.csv` | `02_NC_CV`, last cell | Table S3, part 3 |
| `TableS3_regional_selection_frequency.csv` | `02_NC_CV`, last cell | Table S3, part 4 |
| `TableS4_split_runs.csv` | `02_NC_CV`, "Regional splits" section | Table S4, part 1 |
| `TableS4_by_region.csv` | `02_NC_CV`, same section | Table S4, part 2 |
| `TableS5_coefficients.csv` | `01_NC_predictions` [38] | Table S5, part 1 |
| `TableS5_fold_coefficients.csv` | `02_NC_CV` [8] | Table S5, part 2 |
| `TableS6_baselines.csv` | `02_NC_CV` [11] | Table S6 |
| `Fig5_bin_threshold_fits.csv` | `03_NC_figures`, "Fig. 5 bin-size versions" section | not an SI table: choosing the Fig. 5 bin threshold |
| `MoransI_residuals.csv` | `01_NC_predictions`, last cell | SI text + correlogram figure |

### SI table numbers

The file names don't all match the published SI table numbers. This table gives the published number for each file.

| File(s) | Published SI item |
|---|---|
| `TableS1_site_chain.csv`, `sites_excluded.csv` | Table S1 (site selection) |
| `TableS2_extraction_area.csv` | Table S2 (extraction distance and buffer) |
| none (datasets and the 18 candidates; §2.2 and `TableS3_selection_frequency.csv`) | Table S3 (data sources and candidate variables) |
| `TableS5_coefficients.csv`, `TableS5_fold_coefficients.csv` | Table S4 (coefficients) |
| `TableS3_selection.csv`, `TableS3_selection_frequency.csv`, `TableS3_regional_selection_*.csv` | Table S5 (selection stability) |
| `TableS6_baselines.csv` | Table S6 (baselines) |
| `TableS4_split_runs.csv`, `TableS4_by_region.csv` | Table S7 (regions withheld) |
| `MoransI_residuals.csv` | Text S1 and Fig. S6 (correlogram) |

## The model these tables describe

Eq. 1 is a power law fitted as an ordinary least-squares (OLS) regression in natural-log space. It is fitted to all 1,007 sites (`01_NC_predictions` [37], `statsmodels` OLS):

ln(SSC) = b0 + b1·ln(E) + b2·ln(FP) + b3·ln(pH) + b4·ln(λ) + b5·ln(T) + b6·ln(OM) + b7·ln(PF) + b8·ln(PI)

which is the same as SSC = e^b0 · E^b1 · FP^b2 · … · PI^b8.

| Term | Column name in the data | Units (before the ln) |
|---|---|---|
| E | `Elev_P020_B5000_avg` | m |
| FP | `Soil_FloodProb_P020_B5000_avg` | fraction |
| pH | `Polaris_ph_P020_B5000_med` | pH units |
| λ | `Polaris_lambda_P020_B5000_med` | dimensionless |
| T | `Temp_P020_B5000_med` | °C (PRISM 30-yr normal) |
| OM | `Polaris_om_P020_B5000_med` | % (POLARIS log10 values back-transformed with 10**) |
| PF | `INT_WetFreq_P020_B5000_med` | fraction of days > 1 mm |
| PI | `INT_MaxP95_P020_B5000_med` | mm/hr (95th percentile of wet-hour maximum intensity) |

SSC is the geometric mean suspended sediment concentration (`ssc_mean`, mg/L). All variables are medians or means over the near-channel extraction area: the lower 20% of the mainstem with a 5 km buffer on each side (`P020_B5000`).

## TableS1_site_chain.csv and sites_excluded.csv

These two tables follow how 1,272 sites become the 1,007 model sites. `extraction/11_site_chain.py` rebuilds the chain from the source files and checks that it reproduces `data/Avg_SSC_l48.txt` (1,097 sites) and `PreAct2026.csv` (1,007 sites).

| Step | Removed | Rule | Source |
|---|---|---|---|
| 1,272 → 1,148 | 124 | `ln_ssc_mean` coded 0 (sporadic/discontinuous records) | `extraction/01_to_lower48.py` on `raw/Average SSC data.xlsx` |
| 1,148 → 1,097 | 51 | longitude ≤ −125 or latitude ≤ 24 (Alaska, Hawaii, Puerto Rico) | `extraction/01_to_lower48.py` |
| 1,097 → 1,018 | 41 | NLDI could not trace the upstream mainstem (HTTP 404) | extraction logs `Shp_Out1.csv`/`Shp_Out2.csv` (`02_NC_shapefile_extraction`) |
| | 37 | mainstem shorter than 5 km (`MinLength = 5`) | same |
| | 1 | 20% of the mainstem is shorter than its first flowline segment (USGS05288580) | same |
| 1,018 → 1,007 | 11 | missing soil data in the near-channel extraction | `01_NC_predictions` [8] |

`TableS1_site_chain.csv` has two columns. `stage` is either a removal reason or "Remaining after …". `n` is the count, negative for removals. `sites_excluded.csv` has one row per excluded site: `SITE_NAME`, `LATITUDE`, `LONGITUDE`, `step` and `reason`.

## TableS2_extraction_area.csv

This table shows how the 8-variable model does when the near-channel extraction area changes. It uses the full set of extractions in `data/ByPandB`, which is not distributed (rerunning this table requires the extraction steps). Not every dataset was extracted at every distance: POLARIS (λ, OM, pH) goes up to 20%, elevation up to 25% and flood probability up to 50%. So there are two parts:

- **`all 8 terms`:** all 8 Eq. 1 variables are taken from the same extraction, for P001/P010/P020 × B1000–B5000 (15 extractions).
- **`climate terms only`:** λ, OM, pH, E and FP stay at P020_B5000. The three climate terms (T, PI, PF) are taken from P001, P010, P020, P025, P050, P075 or P100 (all with B5000, except P100, which is the whole NLDI basin and is the same for every buffer; B1000 is used).

The OLS is refitted with the 8 Eq. 1 variables (not re-selected) for every option. All 22 options use the same 995 sites: the model sites whose 8 variables are present and > 0 in every option. The 12 sites dropped are mostly sites where a small buffer gives elevation ≤ 0. Every option also uses the same cross-validation (`RepeatedKFold(5 folds, 20 repeats, random_state=0)`, 100 folds), so the options differ only in the extraction area.

| Column | Meaning | How it is calculated |
|---|---|---|
| `varied` | Which part of the comparison: `all 8 terms` or `climate terms only` | |
| `extraction` | The ByPandB extraction (`P###_B####`) the varied terms come from | |
| `P` | % of the mainstem length upstream of the gage. P001 is a circle of radius B around the gage; P100 is the whole basin | |
| `B_m` | Buffer distance in m on each side of the channel (P001: circle radius; P100: not used) | |
| `n` | Sites (995 for every row) | |
| `R2`, `adj_R2`, `AIC` | Fit of the OLS on all 995 sites | `statsmodels` OLS |
| `CV_R2_mean`, `CV_R2_SD` | Mean and SD of R² over the 100 validation folds | `cross_validate(LinearRegression(), ..., cv=RepeatedKFold(...))` |
| `CV_RMSE_mean` | Mean validation RMSE in ln units | |

Note: the P020_B5000 rows use 995 sites, not 1,007, so their R² (0.453) is slightly different from the full model (0.452).

## Variable selection (used by Table S3)

`backward_select()` in `02_NC_CV` repeats the screening from `01_NC_predictions` [16]–[35]:
1. Fit OLS of ln(SSC) on the ln of every candidate.
2. Drop every variable whose p-value is above the cut.
3. Refit and repeat.

The cuts are applied once each, in order: 0.5, 0.2, 0.05, 0.05, 0.005.

There are two candidate sets, both copied from `01_NC_predictions` [13]:
- `clean_cols3`: 18 variables, the set the paper's selection starts from.
- `clean_cols`: 36 variables, the larger set before the covarying variables were removed.

On all 1,007 sites, the procedure returns the 8 Eq. 1 variables plus bulk density (`Polaris_bd_P020_B5000_med`, p = 0.00498). The notebook checks this before using the function. Bulk density is then removed by hand in `01_NC_predictions` [35].

## TableS3_selection.csv

This table checks whether selecting the variables with all sites (including the later test sites) inflated the test score (information leakage). There is one row per selection run. Every run's variables are fitted on the same 704 training sites, cross-validated on the same 5 folds, and scored on the same 303 test sites, so the rows differ only in which variables were selected and on which sites.

| Column | Meaning |
|---|---|
| `run` | Which selection: the published Eq. 1; the selection result on all sites (Eq. 1 + bulk density); selection on the 704 training sites only, from 18 or from 36 candidates |
| `selected_on` | Sites used for the selection |
| `n_candidates` | Size of the candidate set (18 = `clean_cols3`, 36 = `clean_cols`) |
| `n_selected` | Number of variables selected |
| `same_as_Eq1` | True if the selected set is exactly the 8 Eq. 1 variables |
| `added_vs_Eq1`, `missing_vs_Eq1` | Variables selected that are not in Eq. 1, and Eq. 1 variables that were not selected |
| `CV_R2_mean`, `CV_R2_SD` | Mean and SD of R² over the 5 validation folds of the training sites |
| `test_R2`, `test_RMSE` | R² and RMSE (ln units) on the 303 test sites, for the model fitted on all 704 training sites |
| `selected` | The selected variables, separated by `; ` |

Note: in the training-only rows, the selection itself used all 704 training sites, so the 5-fold CV R² in those rows is still slightly optimistic. The test R² is the clean comparison.

## TableS3_selection_frequency.csv

This table shows how stable the selection is. There is one row per candidate in `clean_cols3` (18), sorted by bootstrap frequency.

| Column | Meaning | How it is calculated |
|---|---|---|
| `variable` | Candidate variable | |
| `in_Eq1` | In the published 8-variable model | |
| `selected_all_sites` | Selected when the selection is run on all 1,007 sites | `backward_select(df_filtered, clean_cols3)` |
| `selected_training_only` | Selected when the selection is run on the 704 training sites | `backward_select(train, clean_cols3)` |
| `folds_selected_of_5` | Number of the 5 CV training subsets (about 563 sites each) in which it was selected | the same `KFold(5, shuffle=True, random_state=42)` as the CV |
| `bootstrap_pct` | % of 100 bootstrap resamples in which it was selected | each resample draws 704 sites with replacement from the training sites (`np.random.default_rng(42)`) |

The notebook also prints how often the selection returns exactly the Eq. 1 set, how often it includes all 8 Eq. 1 variables, and the range of selected-set sizes.

## TableS3_regional_selection_runs.csv

This is the selection-leakage check (`TableS3_selection.csv`) repeated with regional splits. It uses the same 20 seeds and split types as `TableS4_split_runs.csv` (random, USGS gage part, HUC2, HUC4; the groups are described under "Regional groups" below). In each run:
1. `backward_select()` (18 candidates) is run on the training sites only.
2. The selected variables are fitted on those sites and scored on the held-out sites.
3. The fixed Eq. 1 variables are scored on the same split for comparison.

There is one row per split type and seed.

| Column | Meaning |
|---|---|
| `split`, `seed` | Split type and `random_state` (0–19), identical to the splits in `TableS4_split_runs.csv` |
| `n_train`, `n_test` | Sites in the training and test sets |
| `n_selected` | Number of variables the selection kept |
| `n_shared_with_Eq1` | How many of the selected variables are among the 8 Eq. 1 variables |
| `same_as_Eq1` | True if the selected set is exactly the Eq. 1 set |
| `test_R2_selected` | Test R² of the variables selected on the training sites only. This is the leakage-free score |
| `test_R2_Eq1` | Test R² of the fixed Eq. 1 variables on the same split. Eq. 1 was chosen with all sites, so this score has a little selection leakage |
| `test_R2_diff` | `test_R2_selected` − `test_R2_Eq1` |
| `selected` | The selected variables, separated by `; ` |

## TableS3_regional_selection_frequency.csv

There is one row per candidate (18). `in_Eq1` marks the Eq. 1 variables. Each other column is a split type and gives the % of its 20 seeds in which the candidate was selected.

## Regional groups (used by Table S4)

There are four ways of grouping sites, from large regions down to small basins:

| Grouping | Source | Groups | Sites per group |
|---|---|---|---|
| USGS gage part | first two digits of the site number (for example, USGS**09**380000 is in part 09, Colorado River). The USGS numbers sites in downstream order within a part, so gages on the same river almost always share a part | 14 | 17–176 (median 56) |
| HUC2 | first 2 digits of the HUC6 below | 18 | 11–132 (median 40) |
| HUC4 | first 4 digits of the HUC6 below | 177 | 1–30 (median 4) |
| HUC6 | the WBD HU6 polygon each gage falls in, from `data/site_huc.csv` (written by `extraction/12_site_huc_wbd.py`) | 252 | 1–28 (median 3) |

All Table S4 runs use the 8 Eq. 1 variables and the same log-space OLS. Only the way sites are split changes.

## TableS4_split_runs.csv

There is one row per split and seed: 20 seeds (0–19) for each of the five kinds of split.

| Column | Meaning | How it is calculated |
|---|---|---|
| `split` | `random (no groups)`: sites are assigned to train/test at random (`ShuffleSplit(test_size=0.3)`), with `KFold(5, shuffle=True)` CV on the training sites. `USGS gage part`, `HUC2`, `HUC4`, `HUC6`: whole groups are assigned to train or test (`GroupShuffleSplit(test_size=0.3)`), with `GroupKFold(5)` CV over the training groups, so no group is in both | |
| `seed` | `random_state` of the split (0–19) | |
| `n_train`, `n_test` | Sites in the training and test sets. For a grouped split, `test_size=0.3` is 30% of the *groups* (for example, 4 of 14 parts), so the number of sites varies with which groups are drawn | |
| `n_test_groups` | Number of groups in the test set (0 for the random split) | |
| `CV_R2` | Mean R² over the 5 validation folds within the training set | `cross_validate(..., scoring="r2")` |
| `test_R2`, `test_RMSE` | R² and RMSE (ln units) on the test sites, from the model fitted on all training sites | `r2_score`, sqrt(`mean_squared_error`) |
| `test_bias` | Mean of ln(observed) − ln(predicted) on the test sites. Positive means under-prediction | |

The notebook prints the mean and SD of each column over the 20 seeds.

## TableS4_by_region.csv

This table holds out one group at a time (`LeaveOneGroupOut`): each group is predicted by the model fitted on all the other groups. There are per-group rows for the 14 gage parts and the 18 HUC2 regions. The `all` rows pool the held-out predictions for each grouping (including HUC4 and HUC6), so every site is predicted by a model that never saw its own group.

| Column | Meaning | How it is calculated |
|---|---|---|
| `grouping` | `USGS gage part`, `HUC2`, `HUC4` or `HUC6` | |
| `group`, `name` | Group code and name (USGS part names; HUC2 region names from the WBD). `all` marks a pooled row | |
| `n` | Sites in the group (1,007 for a pooled row) | |
| `R2` | R² within the held-out group. It measures how well the model ranks sites *inside* that group, judged against that group's own mean; it can be negative even when the group's overall level is about right. In a pooled row it is the R² over all 1,007 held-out predictions | `r2_score` |
| `RMSE` | RMSE in ln units | |
| `bias` | Mean of ln(observed) − ln(predicted). Positive means the group is under-predicted | |
| `bias_factor` | exp(bias): the typical multiplicative miss (1.5 means observed SSC is about 1.5× the prediction) | |

## TableS5_coefficients.csv

There is one row per term. `const` is the intercept. The other rows are sorted by the absolute standardized coefficient, largest first.

| Column | Meaning | How it is calculated |
|---|---|---|
| `term` | Model term | `const` or the column name of the variable |
| `exponent` | Fitted coefficient. For a variable this is its exponent in Eq. 1; for `const` it is ln of the multiplier, so the multiplier is e^const | `mlr.params` |
| `SE` | Standard error of the exponent. This is the usual OLS standard error, which assumes the residual spread is the same everywhere | `mlr.bse` |
| `CI95_low`, `CI95_high` | 95% confidence interval for the exponent from the usual OLS standard errors (exponent ± t(0.975, 998) · SE) | `mlr.conf_int(alpha=0.05)` |
| `p` | Two-sided p-value of the t-test that the exponent is 0, using the usual OLS standard errors | `mlr.pvalues` |
| `SE_HC3` | Robust standard error (HC3): it doesn't assume the residual spread is constant. Used because the Breusch-Pagan test shows the spread is not constant (p ≈ 2e-19, `01_NC_predictions` last cell) | `mlr.get_robustcov_results(cov_type="HC3").bse` |
| `CI95_low_HC3`, `CI95_high_HC3` | 95% confidence interval from the robust standard errors | `.conf_int(alpha=0.05)` of the HC3 results |
| `p_HC3` | p-value from the robust standard errors | `.pvalues` of the HC3 results |
| `standardized` | Standardized coefficient: the change in ln(SSC), in standard deviations, for a one-standard-deviation change in ln(variable). Because it doesn't depend on units, the terms can be compared and ranked. Blank for `const` | exponent × SD(ln variable) / SD(ln SSC), with sample SDs over the 1,007 sites |
| `VIF` | Variance inflation factor: how much this exponent's variance is inflated by correlation with the other 7 variables. A VIF of 1 means no correlation; values above 5–10 are usually treated as a problem. Blank for `const` | `statsmodels` `variance_inflation_factor` on the design matrix with the constant: 1 / (1 − R²), where R² comes from regressing that ln variable on the other 7 |
| `rank_abs_std` | Rank of the absolute standardized coefficient (1 = largest effect) | rank of \|standardized\| |

Notes:
- The exponent is the same under OLS and HC3; only the standard errors, confidence intervals and p-values differ.
- t-tests use 1,007 − 9 = 998 residual degrees of freedom.

## TableS5_fold_coefficients.csv

This table shows how stable the exponents are across the cross-validation folds.

The 1,007 sites are split once into 704 training and 303 test sites (`train_test_split`, `test_size=0.3`, `random_state=42`). The 704 training sites are then split into 5 folds (`KFold(5, shuffle=True, random_state=42)`). Each fold's model is fitted on the other 4 folds, which is about 563 sites. The fits use scikit-learn `LinearRegression` on the ln-transformed variables, which is the same model as Eq. 1.

| Column | Meaning | How it is calculated |
|---|---|---|
| `term` | `const` (intercept, ln units) or the column name of the variable | |
| `fold1` … `fold5` | Coefficient fitted when that fold is held out | `intercept_` and `coef_` of each fitted model (`cross_validate(..., return_estimator=True)`) |
| `mean` | Mean of the 5 fold coefficients | |
| `SD` | Standard deviation of the 5 fold coefficients | sample SD (ddof = 1) |
| `CV_pct` | Coefficient of variation in %: how much the coefficient changes from fold to fold, relative to its size | 100 × SD / \|mean\| |

## TableS6_baselines.csv

This table compares Eq. 1 with simpler models, all using the same split and folds as above.

| Column | Meaning | How it is calculated |
|---|---|---|
| `model` | Model name. `Null (training mean)` predicts the mean ln(SSC) of the training sites for every site. `ln PPT (basin average) only` regresses ln(SSC) on ln(PRISM 30-yr normal precipitation averaged over the NLDI basin, `PPT_P100_B5000_avg` in `data/basin_ppt.csv`, mm/yr), the same variable as Fig. 3b. `ln DA only` regresses ln(SSC) on ln(drainage area, `DA_sqkm2026`, km²). `Eq. 1 (8 variables)` is the full model | |
| `n_predictors` | Number of predictor variables | |
| `CV_R2_mean`, `CV_R2_SD` | Mean and SD of R² over the 5 validation folds (training sites only) | `cross_validate`, scoring `r2` |
| `CV_RMSE_mean` | Mean validation-fold RMSE in ln units. exp(RMSE) is a typical multiplicative error | `cross_validate`, scoring `neg_root_mean_squared_error` (sign flipped) |
| `test_R2` | R² on the 303 held-out test sites, for the model fitted on all 704 training sites | `r2_score` |
| `test_RMSE` | RMSE on the 303 test sites, ln units | sqrt(`mean_squared_error`) |

A negative R² means the model does worse on the held-out sites than predicting their own mean. That is expected for the null model, which predicts the training mean.

## MoransI_residuals.csv

This table tests whether the Eq. 1 residuals of nearby sites are more alike than chance (spatial autocorrelation). The residual is ln(observed SSC) − ln(predicted SSC), from `PreAct2026.csv`, for all 1,007 sites. It is the same as the OLS residual of Eq. 1. Distances are great-circle distances between gage coordinates (Earth radius 6,371 km).

Moran's I is about 0 when nearby residuals are unrelated. Its expected value with no autocorrelation is −1/(n − 1) = −0.001. Positive values mean nearby sites have similar residuals.

| Column | Meaning | How it is calculated |
|---|---|---|
| `weights` | Which sites count as neighbours. "k nearest neighbours" means each site's k closest sites, each weighted 1/k. "distance band a–b km" means every pair of sites more than a and at most b km apart, each weighted 1 | `sklearn` `BallTree(metric="haversine")` for the neighbours, a pairwise haversine matrix for the bands |
| `n_pairs` | Number of neighbour pairs (ordered, so A→B and B→A both count) | n·k, or the number of pairs in the band |
| `median_distance_km` | Median distance between neighbour pairs | |
| `I` | Moran's I | (n / S0) · Σᵢⱼ wᵢⱼ zᵢ zⱼ / Σᵢ zᵢ², where z = residual − mean residual and S0 = Σ wᵢⱼ. For k nearest neighbours this reduces to z·(mean of neighbours' z) / z·z |
| `E_I` | Expected I with no spatial autocorrelation | −1/(n − 1) |
| `perm_p` | One-sided permutation p-value (are nearby residuals more alike than random?) | the residuals are shuffled among sites 999 times (`np.random.default_rng(42)`); p = (1 + number of shuffles with I ≥ observed) / 1,000. The smallest possible value is 0.001 |
| `perm_2.5`, `perm_97.5` | Range of I that contains the middle 95% of the shuffled values (the grey band in the correlogram) | percentiles of the 999 shuffled values |

The correlogram figure is `figures/NC_FigS_Correlogram`. Each distance band's I is plotted at the midpoint of the band.

## Fig5_bin_threshold_fits.csv

This table shows the Fig. 5 trend lines for three minimum bin sizes. Each panel uses 30 log-spaced bins of the x variable. The red squares are the median SSC of bins with more than `min_sites_per_bin` sites, and the dashed line is the power law fitted to those same squares: `linregress` of ln(median SSC) on ln(mean x of the bin). The figures are `figures/NC_Fig5_bins10/15/20`.

| Column | Meaning |
|---|---|
| `min_sites_per_bin` | `> 10`, `> 15` or `> 20` sites per bin |
| `panel`, `variable` | Fig. 5 panel (a–f) and its x variable |
| `n_bins_fit`, `sites_in_fit_bins` | Number of bins in the fit, and the sites they contain |
| `slope_binned`, `R2_binned`, `p_binned` | Exponent, R² and p of the fit to the binned medians (the dashed line) |
| `slope_all_points`, `R2_all_points` | Exponent and R² of the same power law fitted to all individual sites (not plotted; for reference) |

## Related values printed in the notebooks (not saved as tables)

- `02_NC_CV` [9]: the 95% multiplicative factor for a single site is exp(1.96 × RMSE). It is 12.95 from the mean CV RMSE (1.307) and 10.33 from the hold-out RMSE (1.192). This goes in the SI only.
- `01_NC_predictions` last cell: residual skew, kurtosis, Jarque-Bera and Breusch-Pagan tests, and the residual figure `figures/NC_FigS_Residuals`.
