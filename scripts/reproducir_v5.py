"""Reproduce the V5 paper from a local release, without a model run or network access."""
import argparse
import csv
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = Path("resultados/ensemble_v5.zip")
FAMILIES = (("conjunto", 704), ("conjunto_calor", 64))
FIG = Path("docs/figuras/articulo")
ZONES = ("canal", "cuenca", "Marimelena", "Guasabacoa", "Atares", "bahia")


def members():
    for family, count in FAMILIES:
        for i in range(count):
            yield Path(family) / f"m{i:04}", i


def export(dest):
    """Extract exactly the summaries needed here, leaving the full archives untouched."""
    from salinidad_superficie import celdas
    with (dest / "datos/conjunto/celdas_s11.csv").open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["row", "column"])
        writer.writerows(celdas())
    with ZipFile(dest / ARCHIVE, "x", ZIP_DEFLATED) as out:
        for rel, i in members():
            folder = ROOT / "runs" / rel
            summary = (folder / "resumen.json").read_bytes()
            r = json.loads(summary)
            if r["nan"] or r["dias"] != 120:
                raise ValueError(f"Invalid record in {rel}")
            out.writestr(str(rel / "resumen.json"), summary)
            if i < 128:
                keys = ["edad_sup", "edad_fondo"]
                if i < 64:
                    keys += ["dias", *("serie_" + zone for zone in ZONES)]
                with np.load(folder / "resumen.npz") as data:
                    buf = io.BytesIO()
                    subset = {k: data[k] for k in keys}
                    if i < 64:
                        # Keep just the 11 station series and the transports for tidal classification.
                        row, col = np.array(celdas()).T
                        subset.update(s11_fresh=data["s2_dulce"][:, row, col],
                                      s2_dias=data["s2_dias"], Q=data["Q"])
                    np.savez(buf, **subset)
                    out.writestr(str(rel / "resumen.npz"), buf.getvalue())


def prepare(work):
    # Copy only inputs. Never seed the output folder with previously generated plots or tables.
    for rel in ("scripts", "caso_2023", "datos/conjunto", "datos/batimetria", "datos/mapa", "datos/marea",
                "datos/landsat", "datos/forzamiento/sst"):
        shutil.copytree(ROOT / rel, work / rel, ignore=shutil.ignore_patterns("__pycache__"))
    result = work / "resultados"
    result.mkdir()
    for name in ("jica_sal_superficie_704.csv", "age_restarts_v5.csv"):
        shutil.copyfile(ROOT / "resultados" / name, result / name)
    thermal = result / "termico_2023"
    thermal.mkdir()
    shutil.copyfile(ROOT / "resultados/termico_2023/model_2023.npz", thermal / "model_2023.npz")
    (work / FIG).mkdir(parents=True)
    for family in ("mecanismo", "anios", "robustez", "robustez_largo", "salinidad", "dos2002", "inversa2002", "termico"):
        for folder in (ROOT / "resultados" / family).glob("m[0-9][0-9][0-9][0-9]"):
            shutil.copytree(folder, work / "runs" / family / folder.name)
    with ZipFile(ROOT / ARCHIVE) as src:
        for rel, i in members():
            folder = work / "runs" / rel
            folder.mkdir(parents=True)
            for name in (["resumen.json", "resumen.npz"] if i < 128 else ["resumen.json"]):
                (folder / name).write_bytes(src.read(str(rel / name)))


def check(work):
    result = work / "resultados"
    with (result / "conjunto/prob_zonas.csv").open() as stream:
        bay = next(row for row in csv.DictReader(stream) if row["zona"] == "bahia")
    if int(bay["n"]) != 128:
        raise ValueError("Check A+B sample size")
    np.testing.assert_allclose([float(bay[k]) for k in ("p5", "p50", "p95")],
                               [5.6, 7.8, 10.4], atol=.05, rtol=0)
    with (result / "conjunto/sobol.csv").open() as stream:
        q = next(row for row in csv.DictReader(stream)
                 if row["metrica"] == "edad_media_d_bahia" and row["parametro"] == "qfac")
    np.testing.assert_allclose([float(q[k]) for k in ("S1", "ST")], [.86, .67], atol=.005, rtol=0)
    thermal = (result / "conjunto_calor64.txt").read_text()
    if not all(s in thermal for s in ("64/64 miembros emparejados", "59/64", "1/64", "no evaluable")):
        raise ValueError("Check the thermal pairs and the classification of C6")
    if "C8: no se estima" not in thermal:
        raise ValueError("The A-only design cannot yield total Sobol indices")
    with (result / "sobol_metamodelo_v5.csv").open() as stream:
        meta = {(r["zona"], r["entrada"]): r for r in csv.DictReader(stream)}
    q = meta["bahia", "qfac"]
    np.testing.assert_allclose([float(q[k]) for k in ("ST", "ST_p2.5", "ST_p97.5", "S1", "Q2")] + [float(meta["bahia", "campo de error y resto"]["ST"])],
                               [.83, .79, .87, .81, .89, .09], atol=.0055, rtol=0)
    with (result / "pares_necesarios_v5.csv").open() as stream:
        pairs = {int(r["pares"]): r for r in csv.DictReader(stream)}
    np.testing.assert_allclose([float(pairs[16][k]) for k in ("mediana_p2.5_d", "mediana_p97.5_d", "cociente_p2.5", "cociente_p97.5", "P_C1_robusta")]
                               + [float(pairs[64]["P_C1_robusta"])], [3.82, 7.12, .73, 1.36, .55, .60], atol=.011, rtol=0)
    with (result / "upwind_v5.csv").open() as stream:
        upwind = {r["zona"]: r for r in csv.DictReader(stream)}
    if ([int(upwind[z]["area_upwind_pct"]) for z in ("bahia", "canal", "cuenca", "Marimelena", "Guasabacoa", "Atares")] != [53, 23, 26, 88, 63, 73]
            or int(upwind["bahia"]["volumen_upwind_pct"]) != 24):
        raise ValueError("Check the upwind fractions in Text S3")
    if "no evaluable" not in (result / "conjunto/conclusiones.csv").read_text():
        raise ValueError("Missing C6 exclusion")
    if (result / "anios.txt").read_text() != (ROOT / "resultados/anios.txt").read_text():
        raise ValueError("Check the original X4 interannual result")
    for filename in ("interannual_v5.csv", "interannual_windows_v5.csv",
                     "interannual_window_counts_v5.csv", "salinity_references_v5.csv",
                     "matched_2023.csv", "matched_summary_2023.csv", "winter_reference_v5.csv", "paired_thresholds_v5.csv",
                     "stqa_2023.csv", "stqa_summary_2023.csv", "table_S5.csv", "drains_2002_v5.csv",
                     "windows_2002_v5.csv", "spatial_pairs_v5.csv", "spatial_summary_v5.csv",
                     "speed_pairs_v5.csv", "speed_summary_v5.csv", "marimelena_switches_v5.csv",
                     "table_5.csv", "table_S4.csv", "age_coverage_v5.csv", "paired_subsets_v5.csv"):
        with (result / filename).open() as a, (ROOT / "resultados" / filename).open() as b:
            recalc, original = list(csv.reader(a)), list(csv.reader(b))
        if not original or len(original) != len(recalc):
            raise ValueError(f"Different table length for {filename}")
        for row, expected in zip(recalc, original):
            if len(row) != len(expected):
                raise ValueError(f"Different column count for {filename}")
            for x, y in zip(row, expected):
                if x != y:
                    np.testing.assert_allclose(float(x), float(y), atol=1e-6, rtol=0)
    for name in ("fig_matched_2023.pdf", "fig_concept_v5.pdf", "fig01_map_sin_focos.png", "fig_mechanism.pdf", "fig_ensemble.pdf",
                 "fig_discharge_v5.pdf", "fig_heatflux_members.pdf", "fig_age_restarts_v5.pdf", "graphical_abstract_v5.pdf"):
        if (work / FIG / name).stat().st_size == 0:
            raise ValueError(f"Empty figure {name}")


def reproduce(output):
    if output.exists():
        raise FileExistsError(f"Choose a new output directory: {output}")
    with tempfile.TemporaryDirectory(prefix="havana-v5-") as tmp:
        work = Path(tmp)
        prepare(work)
        env = dict(os.environ, MPLBACKEND="Agg", CALOR_N="64", PYTHONDONTWRITEBYTECODE="1")
        # Regenerate the interannual forcing from the nine raw ERDDAP tables offline.
        subprocess.run([sys.executable, "scripts/oisst_anios.py"], cwd=work, env=env, check=True)
        for name in ("oisst_habana_2017_2025.csv", "oisst_huecos_rellenados.txt"):
            path = Path("datos/forzamiento/sst") / name
            if (work / path).read_bytes() != (ROOT / path).read_bytes():
                raise ValueError(f"Reconstructed OISST input differs from archive: {name}")
        for command in ("conjunto.py prueba", "anios.py", "comprobaciones_v5.py", "fig_age_restarts_v5.py", "analisis_conjunto.py", "fig_caudal_v5.py",
                        "sensibilidad_y_pares_v5.py . resultados runs/robustez/m0000/hgrid.gr3",
                        "conjunto_calor.py", "inversa2002.py", "landsat_termico.py analiza",
                        "landsat_termico.py interior", "fig_jica_v2.py", "figuras_v5.py",
                        "figuras_articulo.py 1sf", "figuras_resultados.py mecanismo conjunto sobol robustez",
                        "fig_heatflux.py", "temperatura_2023.py", "stqa_2023.py", "fig_temperatura_2023.py"):
            print(f"Running {command}", flush=True)
            subprocess.run([sys.executable, *("scripts/" + command).split()], cwd=work, env=env, check=True)
        check(work)
        output.mkdir(parents=True)
        shutil.copytree(work / "resultados", output / "resultados")
        shutil.copytree(work / FIG, output / "figuras")
        print(f"V5 checks passed. Output in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path, help="Build the release subset from the full local runs")
    parser.add_argument("--out", type=Path, default=Path("build/reproduced_v5"), help="New results directory")
    args = parser.parse_args()
    if args.export:
        export(args.export)
    else:
        reproduce(args.out)
