# Havana Bay SCHISM ensemble: per-member summaries

Per-member summaries of the two ensembles behind *"What a public-data ensemble cannot see: water renewal in Havana Bay, Cuba"* (Rivera-Rivera et al., in review): the 704-member Sobol ensemble of nine inputs (salinity-only density) and the 64 members rerun with the air–sea heat flux and OISST. Code, configuration, design and every analysis script: https://github.com/alexmanuel27/Modelo-hidrodin-mico. The full model outputs are not deposited (several TB); every member can be regenerated from the design and the code.

## Files

| File | Content |
|---|---|
| `resumenes_conjunto.tar` | `runs/conjunto/mNNNN/resumen.json` and `resumen.npz` for the 704 members (m0000–m0703) |
| `resumenes_conjunto_calor.tar` | the same for the 64 members with heat flux (`runs/conjunto_calor/`) |
| `diseno.csv` | ensemble design: one row per member, the nine inputs in physical units and in the unit hypercube (`u_*`), Saltelli block and index |
| `MANIFEST.tsv` | every file inside the two archives, with size in bytes and SHA-256 |
| `SHA256SUMS` | SHA-256 of the deposited files |

## Per-member files

- `resumen.json`: scalar metrics of the run: days simulated, NaN check, maximum speeds, tidal range in the bay, and for each zone (channel, basin, Marimelena, Guasabacoa, Atarés, whole bay) the mean water age, its 10/50/90th percentiles, the volume fraction older than 30 days, the age drift and the fitted equilibrium age.
- `resumen.npz`: time series every 4 h (`dias`, river discharge `Q`, zone-mean age `serie_*`), surface and bottom age per mesh node at the end of the run (`edad_sup`, `edad_fondo`), surface fresh-water tracer (`dulce_sup`), and age and fresh-water tracer for the last 30 days on the Sentinel-2 grid (`s2_*`).

Variable definitions and units are in the scripts of the code repository (`scripts/caso_real.py`, `scripts/conjunto.py`).

## Licence

CC BY 4.0. The forcing they derive from keeps its own licence (ERA5: Copernicus licence; see `DATA_SOURCES.md` in the code repository).
