"""Fig. 5: bay-mean water age against river discharge (128 base runs) and total Sobol indices.

Run from the repository root, after analisis_conjunto.py. Reads datos/conjunto/diseno.csv,
runs/conjunto/m0000-m0127/resumen.json and resultados/conjunto/sobol.csv.
Usage: python scripts/fig_caudal_v5.py [en|es] [output.pdf]
"""
import csv
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BLUE, GREY, MM = "#0072B2", "#7f7f7f", 1 / 25.4
RIVERS = 2.14  # m3/s, reported total of the three rivers (CIMAB, August 2002)
TEXT = {
    "en": dict(age="Bay-mean water age (d)", q="River discharge (m$^3$ s$^{-1}$)", median="median of 16 runs",
               st="Total Sobol index $S_T$, bay-mean age", carta="Chart survey", alfa="Dredging state",
               semilla="Chart-error field", datum="Datum offset", cd="Bottom drag", vfac="Wind speed",
               vrot="Wind direction", mfac="Tide amplitude", qfac="River discharge"),
    "es": dict(age="Edad media del agua en la bahía (d)", q="Caudal de los ríos (m$^3$ s$^{-1}$)",
               median="mediana de 16 simulaciones", st="Índice total de Sobol $S_T$, edad media de la bahía",
               carta="Levantamiento de la carta", alfa="Estado de dragado", semilla="Error de la carta",
               datum="Desfase del dátum", cd="Arrastre de fondo", vfac="Velocidad del viento",
               vrot="Dirección del viento", mfac="Amplitud de la marea", qfac="Caudal de los ríos"),
}


def rows(path):
    with open(path, newline="") as stream:
        return list(csv.DictReader(stream))


def main(lang="en", out="docs/figuras/articulo/fig_discharge_v5.pdf"):
    t = TEXT[lang]
    base = [r for r in rows("datos/conjunto/diseno.csv") if r["bloque"] in ("A", "B")]
    q = np.array([RIVERS * float(r["qfac"]) for r in base])
    age = np.array([json.loads(Path(f"runs/conjunto/m{int(r['miembro']):04d}/resumen.json").read_text())
                    ["edad_media_d_bahia"] for r in base])
    st = {r["parametro"]: [float(r[k]) for k in ("ST", "ST_lo", "ST_hi")]
          for r in rows("resultados/conjunto/sobol.csv") if r["metrica"] == "edad_media_d_bahia"}
    if len(base) != 128 or len(st) != 9 or abs(np.median(age) - 7.78) > .01:
        raise ValueError("Unexpected ensemble inputs")

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.linewidth": .5, "pdf.fonttype": 42,
                         "axes.spines.top": False, "axes.spines.right": False, "xtick.major.width": .5,
                         "ytick.major.width": .5, "xtick.major.size": 2.5, "ytick.major.size": 2.5})
    fig, (a, b) = plt.subplots(1, 2, figsize=(190 * MM, 70 * MM), constrained_layout=True, width_ratios=[1.15, 1])

    groups = np.array_split(np.argsort(q), 8)
    a.axhline(7, color=GREY, lw=.6, ls=(0, (4, 3)), zorder=0)
    a.text(4.4, 7.08, "7 d", ha="right", va="bottom", fontsize=6.5, color="#595959")
    a.scatter(q, age, s=13, color=BLUE, alpha=.75, lw=.4, edgecolor="white", zorder=2)
    a.plot([np.exp(np.log(q[g]).mean()) for g in groups], [np.median(age[g]) for g in groups],
           color="black", lw=1.4, marker="o", ms=3, zorder=3)
    a.annotate(t["median"], (.76, 9.75), (1.12, 11.5), va="center", arrowprops=dict(arrowstyle="-", lw=.5))
    a.set_xscale("log")
    a.set_xticks([.5, 1, 2, 4], ["0.5", "1", "2", "4"])
    a.minorticks_off()
    a.set(xlim=(.5, 4.5), ylim=(4, 12.6), yticks=range(4, 13, 2), xlabel=t["q"], ylabel=t["age"])

    order = sorted(st, key=lambda p: st[p][0])
    for i, p in enumerate(order):
        color, (value, low, high) = BLUE if p == "qfac" else GREY, st[p]
        b.plot([low, high], [i, i], color=color, lw=1.6, alpha=.55, solid_capstyle="round")
        b.plot(value, i, "o", color=color, ms=5, mec="white", mew=.5)
        b.text(high + .02, i, f"{value:.2f}" if value >= .005 else "<0.01", va="center", fontsize=6.5)
    b.set_yticks(range(9), [t[p] for p in order])
    b.tick_params(axis="y", length=0)
    b.set(xlim=(0, 1), ylim=(-.6, 8.6), xlabel=t["st"])
    for ax, letter in ((a, "(a)"), (b, "(b)")):
        ax.set_title(letter, loc="left", fontweight="bold", fontsize=8)
    fig.savefig(out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
