# Havana Bay ensemble model — public data, configuration and results

Code, input data and model results for *Water renewal in Havana Bay beyond ensemble spread* (Rivera-Rivera et al., in preparation for *Environmental Modelling & Software*).

This V5 review candidate (5.0.0-rc.6) includes the data needed for an offline review. Use the contents of this archive together. The development branch can differ from this snapshot.

The public sources and download records are listed in `DATA_SOURCES.md` and the input directories. `SHA256SUMS` covers the files in this release.

## Contents

| Folder | Content | Licence |
|---|---|---|
| `datos/batimetria/sondeos/` | **2640 depth soundings digitised** from U.S. Hydrographic Office chart 307 (Spanish surveys to 1879 and to 1887), in WGS84, with the 1887→1879 registration | CC BY 4.0 |
| `datos/batimetria/superficies/` | Two bathymetric grids, their difference, and volumes per chart and dredging state | CC BY 4.0 with source attribution |
| `datos/mapa/` | Natural Earth 1:50m country outlines for the Cuba inset | Public domain |
| `datos/batimetria/fuentes/` | Redistributable inputs: GEBCO 2026 subset, OpenStreetMap coastline and rivers (Overpass snapshots), chart metadata, download log | GEBCO: public domain; OSM: **ODbL** |
| `datos/malla/` | SCHISM mesh (`hgrid.gr3`, `hgrid.ll`), 4832 nodes | CC BY 4.0 + ODbL (coastline © OpenStreetMap contributors) |
| `datos/marea/` | EOT20 tidal harmonics around the bay | CC BY 4.0 (EOT20, Hart-Davis et al. 2021) |
| `datos/forzamiento/sflux/` | ERA5 atmospheric forcing converted to SCHISM `sflux` | Copernicus licence (contains modified Copernicus Climate Change Service information) |
| `datos/forzamiento/glorys/` | GLORYS12V1 salinity subset and download record | Copernicus Marine Service |
| `datos/landsat/` | Scene statistics, 2023 water pixels, acquisition times and co-located ST_QA values | Landsat, USGS |
| `datos/conjunto/` | Saltelli ensemble design (704 members, 9 inputs) and post-processing weights (zones, Sentinel-2 grid, channel section) | CC BY 4.0 |
| `resultados/` | Post-processed results of every analysis; per-member summaries of the mechanism, robustness, tracer, salinity, heat-flux, multi-year, 2002 and inverse-test runs (`resultados/<family>/mNNNN/`) | CC BY 4.0 |
| `docs/protocolo_*.md` | Analysis protocols and amendments, including the exploratory 2023 comparison specified before reading the new temperature fields | CC BY 4.0 |
| `docs/historial/` | Dated history of committed protocols in the working repository and checksums for the two local revision protocols | CC BY 4.0 |
| `scripts/` | Full processing chain, from downloads to post-processing | MIT |
| `cluster/` | SCHISM build and Slurm templates for CÉCI clusters | MIT |
| `docs/figuras/` | Working figures | CC BY 4.0 |

The 704 baseline runs and 64 paired runs with heat exchange and OISST have separate summary archives (about 2 GB in total). Their Zenodo DOI is pending.

Not included (licence or size), but downloaded by the scripts: the chart scans (Harvard GeoTIFF, Leventhal JPEG), the harbour-pilot PDF and the JICA (2004) report (cited, copyrighted), raw ERA5 (Copernicus CDS account), FES2022 (free AVISO+ account), SCHISM source code (Apache 2.0, commit 09f407e8).

## A complete three-dimensional example

The portable `caso_2023/` directory contains the central thermal case for 1 January through 30 April 2023. It includes projected and geographic grids (`hgrid.gr3` and `hgrid.ll`), bathymetry in metres, 16 terrain-following levels (`vgrid.in`), initial tracer fields, river sources, tidal harmonics, OISST temperatures, hourly atmospheric inputs, a parameter file and a run script. All forcing files are local. The case reproduces a numerical experiment with constant inventory flows. The 120-day simulation on Lemaître4 took 4 h 57 min using 11 ranks (about 55 allocated core-hours). Across all 720 four-hourly outputs the maximum absolute difference in bay-mean age from the original run was below 0.000001 day. It is not a forecast of the actual 2023 river discharge.

To inspect the fields without running SCHISM, install Python, NumPy, Matplotlib and netCDF4, then run these examples from the release root.

```sh
python scripts/ver_caso_2023.py
python scripts/ver_caso_2023.py --field AGE_1 --node 2263 --out build/age.png
```

The example shows the uppermost model level and a vertical profile on the native mesh. The default temperature plot is saved as `build/snapshot_2023.png`. The NetCDF file `resultados/termico_2023/snapshot_2023.nc` contains a single model output at 16:00 UTC on 3 February 2023, close to the Landsat overpass. It includes temperature, salinity, labelled-water age in days, both horizontal velocity components, vertical coordinates, surface elevation, wet/dry flags and mesh connectivity. Coordinates are in UTM zone 17N. Connectivity starts at zero. The viewer accepts one-based SCHISM node numbers. The figure in the article uses interpolation at acquisition time, not this single snapshot.

For the full simulation, copy `caso_2023/` to a new working directory. Use a fresh SCHISM workspace for the build templates `cluster/compilar_schism_ceci.sh` (AGE) and `cluster/compilar_combine_hotstart.sh` (combiner), since the former replaces the build directory, or set `SCHISM_BIN` to an equivalent installation. From the copy, use `sbatch run.sh` on Lemaître4 or `bash run.sh` in an equivalent MPI environment with 11 available ranks. The script checks inputs, creates a new `simulation/` directory and advances six 20-day segments. Four ranks compute and seven write. Keep sufficient disk space for the half-hourly fields (allow 20 GB). The case directory is a frozen input set. `scripts/caso_termico_2023.py` documents how it was assembled from the original multi-year experiment.

To extract the matched fields from that rerun, replace the first argument below with the path to its outputs. The original 2023 four-hourly age series provides a check on the repeated simulation.

```sh
python scripts/extraer_termico_2023.py caso_2023/simulation/outputs datos/conjunto/posproceso_malla.npz resultados/anios/m0012 build/repeat_2023
```

## Reproduce the main results offline

Use the release root as the working directory. With Python, NumPy, SciPy, Matplotlib and Pillow installed, this check needs neither SCHISM nor a cluster. The tested versions were Python 3.11.16, NumPy 2.4.6, SciPy 1.17.1, Matplotlib 3.11.2 and Pillow 12.3.0.

```sh
shasum -a 256 -c SHA256SUMS
python scripts/reproducir_v5.py
```

On Linux, `sha256sum -c SHA256SUMS` is equivalent. The script runs the analyses in a temporary directory, starting with no generated plots. It writes the following files under `build/reproduced_v5/`. Use `--out another_directory` for another run. Choose a new directory each time to preserve previous results.

| Paper | Reproduced files |
|---|---|
| Figures 1–6 | `figuras/` contains `fig_concept_v5.pdf`, `fig01_map_sin_focos.png`, `fig_mechanism.pdf`, `fig_ensemble.pdf`, `fig_discharge_v5.pdf` (Fig. 5) and `fig_heatflux_members.pdf` |
| Figure 7, Table S7 and Text S8 | `figuras/fig_matched_2023.pdf`, `resultados/matched_2023.csv`, `resultados/matched_summary_2023.csv` and `resultados/winter_reference_v5.csv` |
| Text S9 and Table S8 | `resultados/stqa_2023.csv` (all dates and filters) and `resultados/stqa_summary_2023.csv` (counts and contrasts) |
| Text S10 and Table S9, 2016 | `resultados/spatial_summary_v5.csv` (A+B, A and thermal A) and `resultados/spatial_pairs_v5.csv` (one row per matched pair) |
| Section 4.2 and Text S10, 2016–2025 | `resultados/interannual_v5.csv` (ten central pairs, zone ages and ranks) and `resultados/anios.txt` (original X4 test) |
| Text S10, final 10, 20, 30 and 40 days | `resultados/interannual_windows_v5.csv` (40 year–window rows) and `resultados/interannual_window_counts_v5.csv` (four summaries) |
| Section 4.3 and Text S5 | `resultados/salinity_references_v5.csv` (station means and both salinity references) |
| Text S10 and Table S9, 2002 | `resultados/drains_2002_v5.csv` (six inflow scenarios) and `resultados/windows_2002_v5.csv` (four windows per scenario) |
| Text S3, paired speed check | `resultados/speed_pairs_v5.csv` (64 pairs and inclusion flags) and `resultados/speed_summary_v5.csv` (all and retained pairs) |
| Text S10, margins in the 13 switches | `resultados/marimelena_switches_v5.csv` (thermal ages, difference and indicator for less than 12 hours) |
| Matched age thresholds | `resultados/paired_thresholds_v5.csv`, including the two exploratory control-distribution checks |
| Table S12 and Table S3 | `resultados/conjunto/{prob_zonas,conclusiones,sobol}.csv` and `resultados/conjunto_calor64.txt` |
| Table S4 | `resultados/table_S4.csv`, one row per model configuration in table order |
| Table 3 | `figuras/fig_jica_comparison_v2.csv` contains the station and seasonal comparisons. See also `resultados/landsat_termico.txt` and `resultados/landsat_interior.txt` |
| Table 4 | `resultados/table_5.csv` and `resultados/inversa2002.txt` |
| Table S5 (including C2 and counts above 14 days in both configurations) and Text S5 | `resultados/table_S5.csv`, `resultados/text_S5.csv` and station salinities in `resultados/pairs_v5.csv` |
| Table S6, Fig. S16 and paired checks | `figuras/fig_age_restarts_v5.pdf`,  `resultados/age_coverage_v5.csv`, `resultados/paired_subsets_v5.csv`, `resultados/tide_only.csv` and `resultados/winter_contrast_v5.csv` |
| Table S11 | `resultados/conjunto/sobol.csv` (total and first-order Sobol indices by zone) |
| Text S11, polynomial check of the Sobol indices | `resultados/sobol_metamodelo_v5.csv` (first-order and total indices from a polynomial fitted to the 704 members, with Q² by zone) |
| Text S4, number of pairs | `resultados/pares_necesarios_v5.csv` (resampling of the 64 matched pairs in groups of 4 to 64) |
| Text S3, transport scheme | `resultados/upwind_v5.csv` (share of each zone's area and volume with first-order upwind transport) |

The script recomputes figures and summary statistics from archived model outputs. The historical scans, JICA report and full simulation archives are unnecessary for this step. It uses the two precomputed phase means per member in `resultados/jica_sal_superficie_704.csv` and the model grid indices in `datos/conjunto/celdas_s11.csv`. The survey reference values come from the transcription code in `scripts/obs_jica_transcribir.py`. Independent verification against the original report requires the source documents listed in `DATA_SOURCES.md`.

`resultados/ensemble_v5.zip` contains the scalar summaries of 704 baseline and 64 thermal runs. It also contains mean surface and bottom age fields for the 128 A+B and 64 thermal members and four-hourly age and transport series and the freshwater fraction at 11 station cells for the 64 pairs. The other model families are under `resultados/<family>/mNNNN/`, including four source-flow files (`vsource.th`) and the daily thermal series. The script reconstructs the working directory layout from these files. The archive is a subset of the full per-member outputs.

For the initial-water sensitivity test in Text S7 use the 47 pairs with both restarts on day 100. This is a snapshot. The separate `both_day100` row of `paired_subsets_v5.csv` reports the primary 30-day result for those same pairs.

## Reading the spatial comparisons

These exploratory comparisons use the existing simulations. `scripts/comprobaciones_v5.py` ranks the five zones by volume-weighted mean water age using unrounded values, excluding the whole-bay aggregate. The columns C1, C2 and C4 follow Table S12. Neither C1 nor C4 ranks Marimelena.

For days 91–120 of 2016, the 64 A controls are part of the 128 A+B runs. Match each A member to its thermal rerun by member ID. The gap is Atarés minus channel in days. Thermal forcing increased this gap in all 64 pairs (median paired change 1.49 d). The zone with the highest mean age changed from Atarés to Marimelena in 13 pairs. Atarés remained first in 49 pairs and Marimelena in two.

For those 13 switches alone, subtract the Atarés mean from the Marimelena mean **within the thermal run**. The median difference is 0.45 d (range 0.14–1.51 d), with 8 differences below 0.5 d. The half-day count describes the observed margins and was chosen after inspection. It does not define a tie.

The exploratory speed check uses `vmax_bahia` in each member’s `resumen.json`. This is the maximum depth-averaged speed over all in-bay nodes and four-hourly outputs during the 120 days. If either member exceeded 3 m/s, we omitted the entire pair for this check alone. Four controls and ten thermal runs exceeded the limit in ten distinct pairs. For the 54 retained pairs we recomputed the control P95 minus P5 (5.24 d) and median paired increase (5.67 d) for days 91–120. Age increased in all 54, and Atarés remained older than the channel in both configurations throughout this sample. Nine pairs switched from Atarés to Marimelena. Mean age exceeded 14 d in 25 thermal runs and zero controls. This check cannot exclude an effect common to all runs at the open boundary.

In 2002, identify each simulation by both `family` and `member`. The three `dos2002` runs add drains and then runoff to the rivers. The three `inversa2002` runs multiply river and drain flows by 2, 4 and 8 while holding runoff fixed. The primary comparison uses the final 30-day fields (days 93–122). The sensitivity check averages four-hourly zonal series over the final 10, 20, 30 and 40 days. These overlapping windows describe the same six simulations. Marimelena leads over 30 days in all six cases, including rivers alone. In the rivers-only case, Marimelena leads over 30 days and Atarés over the other three windows. `bay_trend_d_per_d` is the slope over the last ten days.

## Reading the ten central pairs

Each row of `interannual_v5.csv` compares the same central settings under one year's forcing, using days 91–120 from 1 January. This is a separate comparison from the 64 input combinations in 2016. The paths in the two source columns are relative to `resultados/`. For 2016, the control and thermal runs are `robustez/m0000` and `robustez/m0005`. For 2017–2025, the thermal run is the even-numbered member of each pair in `anios/` and the control follows it.

We specified X4 on 17 November 2026 (9f09617), after seeing the central 2016 result and before running 2017–2025. The original X4 protocol concerns the change in whole-bay mean age. It was positive in every year but varied by 5.11 d across years, giving partial support under the recorded criterion. The subsequent spatial check is exploratory. The script compares unrounded zonal means from the 30-day fields and verifies the leading zone and the direction of the Atarés–channel contrast against four-hourly series. In both configurations Atarés was older than the channel in every year, and the difference widened in all ten thermal runs. Marimelena displaced Atarés in 2018, 2019 and 2023. It already led in the 2020 control. These counts describe the ten years studied.

The exploratory window check averages the four-hourly volume-weighted series over the last 10, 20, 30 and 40 days of the same simulations. These windows overlap. In each, Atarés was older than the channel in 20/20 runs. Thermal forcing increased bay-mean age in 8, 9, 10 and 10 of the ten pairs and changed the leading zone in 2, 2, 3 and 4 pairs. The gap widened in 8, 9, 10 and 10 pairs, respectively. The years can differ between metrics. The primary 30-day values use mean fields and can differ slightly from series averages.

## Reconstructing the offshore temperature input

The offline check runs `python scripts/oisst_anios.py` in a temporary copy and compares both files against the archive byte for byte. The download script `scripts/descargar_sst_anios.sh` calls the same routine. It averages valid cells for each day, rounds to 0.001 °C and linearly interpolates isolated missing days between adjacent daily means. In `datos/forzamiento/sst/oisst_habana_2017_2025.csv`, zero cells mark interpolated values. Of eight such days, only 23 March 2021, 1 February 2023 and 31 March 2024 enter simulations. A nine-day gap in late December 2023 lies outside the runs and remains missing. See `oisst_huecos_rellenados.txt` in the same folder. Reconstruction stops if any required day remains missing.

## Checking surface salinity

In `salinity_references_v5.csv`, S11 is the mean surface salinity across the station network, averaged over the two tidal phases. The percentage is 100 × (numerator_reference − S11) / (gap_reference − survey_S11). The main comparisons use the same gap of 4.12 between the ensemble median (35.37) and the December survey (31.25). The 2016 variants measure the reduction from their own control (35.215). The 2002 scenarios measure it from the ensemble median. The final row checks the runoff case using the 2016 surface-injection run for both references (35.092). All calculations use unrounded inputs.

## Reading the Landsat uncertainty check

The primary result uses the original ten clear-sky overpasses. The additional check in `scripts/stqa_2023.py` applies the same quality mask to Landsat and SCHISM. It reads `datos/landsat/stqa_2023/` offline and checks the alignment of the source arrays by their checksums. The corresponding entry in `datos/landsat/termico_2023/` must have the same scene ID, time and pixel order. To retrieve a missing quality file, use `python scripts/landsat_stqa_2023.py` with internet access, rasterio, planetary-computer and requests.

In `stqa_2023.csv`, each date has one primary row and four quality checks. Empty contrasts indicate too few pixels (minimum 30 in the bay and 200 at sea). No date meets both count requirements at a fixed cutoff of 1, 1.5 or 2 K. The regional-median filter retains nine dates. Read `original_same_dates_C` as the median unfiltered paired difference on those dates. The two perturbations shift the regional temperatures in opposite directions by one reported pixel uncertainty. They test sensitivity to spatially coherent error. They do not assign a confidence level to the sign. See `docs/protocolo_stqa_2023.md`.

## What the age tracer measures

SCHISM starts the bay interior with zero label concentration and zero age moment. Water entering from sea and rivers carries a unit label and a zero moment. The model divides the moment by local concentration (floor 1e-5) before the spatial average. The initially unlabelled fraction matters especially for the tide-only case.

`resultados/age_restarts_v5.csv` contains 777 records from the original Lemaitre4 restarts. One per ensemble member was available at day 60 or 100 (704 baseline runs) and day 100 (64 thermal runs). The remaining nine records cover two reference configurations and the three mechanism experiments. Each row gives the day, volume-weighted concentration, concentration extrema, reconstructed and archived mean age, and a sensitivity calculation assigning elapsed time to residual unlabelled water. The final fields check the effect of excluding dry nodes with positive depth. These snapshots do not give continuous coverage. Days 91–120 remain the primary averaging window.

The offline check starts with these records. To regenerate them from full run directories including the original restarts, run `python scripts/age_restarts_v5.py > checkpoints.csv` at the model project root with netCDF4 installed. This reads the combined hotstarts and merges the four resident-node files for retained final steps. The full hydrodynamic restarts are outside the release. The elapsed-time sensitivity is calculated locally as the age moment in days plus elapsed days times one minus concentration. It assigns an age of zero at model start to water then present and gives no information about its earlier history.

The 120-day threshold C6 is untestable when labelling begins at the start of a 120-day run. The updated results leave it unclassified. The protocol logs retain the original specification. The restart analysis, paired subsets, shifted windows in Table S5 and additional salinity checks in Text S5 are exploratory. The protocol for 64 pairs followed the initial 16. The added 48 and the 59 with stable baseline ages are sensitivity checks, not independent samples. Small numerical differences are possible across libraries. The checks use the precision reported in the paper.

## Running the simulations

1. Environment: `scripts/instalar_entorno_mac.sh` (conda env `bahia` + SCHISM build), or `cluster/compilar_schism_ceci.sh` on a Slurm cluster.
2. Inputs: `scripts/batimetria/01_descargar.sh`; tide: `scripts/marea_eot20.py` (no account) or `scripts/marea_fes2022.py`.
3. Generate grids and mesh with `scripts/batimetria/07_superficies.py`, `08_batimetria_conjunto.py` and `09_malla.py` in sequence. The two grids and mesh used in the paper are included.
4. One SCHISM case: `scripts/caso_real.py`; ensemble: `scripts/conjunto.py diseno 64` → `generar` → `runs/conjunto/correr_array.sh`.
5. Post-processing per member: `scripts/posproceso.py`.

Folder and variable names are in Spanish (*datos* = data, *malla* = mesh, *marea* = tide, *conjunto* = ensemble, *sondeos* = soundings, *resultados* = results).

Run `python scripts/figuras_v5.py` from the package root to recreate Fig. 1, Fig. S1, Fig. S6 and the graphical abstract. The first two use `docs/figuras/articulo/fig_jica_comparison_v2.csv`. Fig. S6 uses the original Monte Carlo draws from `scripts/prisma_marea.py` and also computes the return-flow estimate with zero river input. The two salinity comparisons refer to the station network. Only the current speeds refer to station 1 in the channel.

## Citation

See `CITATION.cff`. Please also cite the original data sources listed in `DATA_SOURCES.md`.
