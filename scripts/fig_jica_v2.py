#!/usr/bin/env python3
"""Figura 4.4 del articulo: modelo frente a observado en cuatro paneles (S11, estratificacion, corriente, bahia-mar), todas las variantes.
Lee las salidas ya existentes (no calcula nada nuevo): runs/salinidad/m000{0-3}/jica_estaciones.npz (fase II, forzamiento 2016),
runs/dos2002/m000{0-2}/jica_2002_dic.npz (2002), resultados/jica_sal_superficie_704.csv, resultados/landsat_termico.txt y landsat_interior.txt.
  python scripts/fig_jica_v2.py   -> docs/figuras/articulo/fig_jica_comparison_v2.{png,pdf} y .csv
Las observaciones y el cierre de S11 usan las reglas de la fase II sin cambios (dos2002.evalua)."""
import csv, re, sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
from dos2002 import evalua, s_obs                    # noqa: E402
from jica_compara_modelo import observado             # noqa: E402
from salinidad_faseII import OBS_C, celdas, s11_dir     # noqa: E402
from jica_compara_modelo import analiza_miembro, rango_b  # noqa: E402

MES = "2002-12"
F2 = [("Rivers at bottom (control)", 0), ("Rivers in top layer", 1), ("Rivers in whole column", 2), ("Top layer, discharge x1.7", 3)]
D2 = [("Table 4.8 rivers", 0), ("+ drains S4-S6", 1), ("+ drains + ERA5 runoff", 2)]
C16, C02, COBS, CENS = "#0072B2", "#D55E00", "#333333", "#BBBBBB"
CCAL = "#b91c1c"   # flujo de calor: el rojo del resto del articulo


def corriente(z):
    ni = list(z["niveles"]); V = z["V_n"][:, 0, :]; return [float(np.nanmean(V[:, ni.index(n)])) * 100 for n in ("sup", "m5", "m10")]


def landsat():
    t = (RAIZ / "resultados" / "landsat_termico.txt").read_text(); i = (RAIZ / "resultados" / "landsat_interior.txt").read_text()
    pat = r"{k} \(.*?\): n = (\d+), T_bahia - T_mar mediana ([+-][\d.]+) C \(IC95 ([+-][\d.]+) a ([+-][\d.]+)\)"
    def bloque(txt): return {k: tuple(float(x) for x in re.search(pat.format(k=k), txt).groups()) for k in ("fria", "calida")}
    i200 = i[i.index("interior a > 200 m"):i.index("interior a > 300 m")]
    m = re.search(r"modelo con calor \(2016\): fria ([+-][\d.]+), calida ([+-][\d.]+)", t)
    return bloque(t), bloque(i200), (float(m.group(1)), float(m.group(2)))


def main():
    o = observado()
    P = list(csv.DictReader(open(RAIZ / "resultados" / "jica_sal_superficie_704.csv")))
    y = np.array([(float(f["S_creciente_nodo"]) + float(f["S_bajamar_nodo"])) / 2 for f in P]); y = y[~np.isnan(y)]; med = float(np.median(y))
    ens = (float(np.percentile(y, 5)), med, float(np.percentile(y, 95)))
    R, rows = [], []
    cel = celdas()
    for etq, k in F2:   # fase II: S11 y (b) como en salinidad_faseII.py (s11_dir, analiza_miembro), no con dos2002.evalua
        d = RAIZ / "runs" / "salinidad" / f"m000{k}"; z = np.load(d / "jica_estaciones.npz")
        R.append(("2016 forcing, 120 d", etq, {"s11": s11_dir(d, cel), "b": analiza_miembro(z), "rango": rango_b(o)[1]}, corriente(z)))
    for etq, k in D2: z = np.load(RAIZ / "runs" / "dos2002" / f"m000{k}" / "jica_2002_dic.npz"); R.append(("2002 forcing, 122 d", etq, evalua(z, o, MES, med), corriente(z)))
    assert all(abs(R[i][2]["s11"] - v) < 0.01 for i, v in enumerate((35.215, 35.092, 34.487, 34.497, 35.01, 34.63, 34.23))), "S11 no coincide con resultados/*.txt"
    so = s_obs(o, MES); sd = float(np.mean([o[(MES, f, "superficie")][1] for f in ("creciente", "bajamar")])); lo_b, hi_b = R[0][2]["rango"]
    plt.rcParams.update({"font.size": 7, "axes.linewidth": 0.6, "font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(2, 2, figsize=(7.48, 5.2), gridspec_kw={"hspace": 0.5, "wspace": 0.12, "width_ratios": [1, 1]})
    yy = np.arange(len(R))[::-1] + np.array([1] * 4 + [0] * 3)[::-1][::-1] * 0   # filas de las variantes, de arriba abajo
    ypos = [len(R) + 1 - i - (1 if i >= 4 else 0) for i in range(len(R))]; yens = len(R) + 2
    a = ax[0, 0]
    a.axvspan(so - sd, so + sd, color=COBS, alpha=0.18, lw=0); a.axvline(so, color=COBS, lw=1)
    a.plot([ens[0], ens[2]], [yens, yens], color="#888888", lw=3, solid_capstyle="butt"); a.plot(ens[1], yens, "o", color="#555555", ms=4)
    for (grp, etq, e, _), yp in zip(R, ypos): a.plot(e["s11"], yp, "o", color=C16 if grp.startswith("2016") else C02, ms=4.5)
    a.set_yticks([yens] + ypos); a.set_yticklabels(["704-member ensemble (P5-P95)"] + [f"{etq}" for _, etq, _, _ in R]); a.set_xlabel("Mean surface salinity, 11 stations"); a.set_title("(a) Surface salinity", loc="left", fontsize=8)
    a.set_ylim(ypos[-1] - 1.3, yens + 0.7); a.text(so + 0.12, ypos[-1] - 1.0, f"observed Dec 2002: {so:.2f} (band: ±1 SD, Table 4.19)", ha="left", va="center", fontsize=5.5, color=COBS)
    b = ax[0, 1]; b.axvspan(lo_b, hi_b, color=COBS, alpha=0.18, lw=0)
    for (grp, etq, e, _), yp in zip(R, ypos): b.plot(e["b"]["b_n"]["media"], yp, "o", color=C16 if grp.startswith("2016") else C02, ms=4.5)
    b.axvline(lo_b / 2, color=COBS, lw=0.6, ls=":"); b.text(lo_b / 2 + 0.05, ypos[-1] - 1.0, "dotted: contradicts below", ha="left", va="center", fontsize=5.5, color=COBS)
    b.set_yticks(ypos); b.set_yticklabels([]); b.set_ylim(a.get_ylim()); b.set_xlim(0, 6); b.set_xlabel("Bottom - surface salinity, station network"); b.set_title("(b) Stratification", loc="left", fontsize=8)
    b.text((lo_b + hi_b) / 2, yens, f"observed\n{lo_b:.1f}-{hi_b:.1f}", ha="center", va="center", fontsize=6, color=COBS)
    c = ax[1, 0]; xs = np.arange(3); c.bar(xs, [OBS_C["sup"], OBS_C["m5"], OBS_C["m10"]], width=0.62, color=CENS, label="observed", zorder=1)
    for (grp, etq, e, cu), k in zip(R, range(len(R))): c.plot(xs + (k - 3) * 0.07, cu, "o", color=C16 if grp.startswith("2016") else C02, ms=3.5, zorder=3)
    c.set_ylim(0, 19.5); c.set_xticks(xs); c.set_xticklabels(["Surface", "5 m", "10 m"]); c.set_ylabel("Speed, station 1 (cm/s)"); c.set_title("(c) Channel currents", loc="left", fontsize=8)
    d = ax[1, 1]; W, I, M = landsat(); xs = np.array([0, 1.0])
    for off, (blk, col, etq) in zip((-0.16, 0.16), ((W, "#7F7F7F", "Whole bay"), (I, "#222222", "Interior > 200 m"))):
        v = [blk[k][1] for k in ("fria", "calida")]; lo = [blk[k][2] for k in ("fria", "calida")]; hi = [blk[k][3] for k in ("fria", "calida")]
        d.errorbar(xs + off, v, yerr=[np.array(v) - lo, np.array(hi) - v], fmt="s", color=col, ms=4, capsize=2, lw=0.8, label=f"Landsat, {etq}")
    d.plot(xs, list(M), "D", color=CCAL, ms=4.5, label="Model with heat flux (2016)"); d.axhline(0, color=COBS, lw=0.5)
    d.set_xticks(xs); d.set_xticklabels(["Cool season (Nov-Mar)", "Warm season (Jun-Sep)"]); d.set_ylabel("Bay - open sea (deg C)"); d.set_title("(d) Surface temperature", loc="left", fontsize=8); d.legend(frameon=False, fontsize=5.8, loc="upper left")
    c.text(0.02, 0.97, "dots: Phase II (blue) and 2002 (orange) variants, left to right as in (a)", transform=c.transAxes, fontsize=5.5, va="top", color="#555555")
    for q in ax.ravel(): q.spines[["top", "right"]].set_visible(False)
    out = RAIZ / "docs" / "figuras" / "articulo"
    for ext in ("png", "pdf"): fig.savefig(out / f"fig_jica_comparison_v2.{ext}", dpi=300, bbox_inches="tight")
    with open(out / "fig_jica_comparison_v2.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["panel", "serie", "variante", "valor", "lo", "hi", "observado", "fuente"])
        w.writerow(["a_S11", "704 miembros", "mediana (P5-P95)", f"{ens[1]:.3f}", f"{ens[0]:.3f}", f"{ens[2]:.3f}", f"{so:.2f}", "resultados/jica_sal_superficie_704.csv"])
        for grp, etq, e, cu in R:
            fuente = "runs (salinidad_faseII: s11_dir, analiza_miembro)" if grp.startswith("2016") else "runs (dos2002.evalua)"
            w.writerow(["a_S11", grp, etq, f"{e['s11']:.3f}", "", "", f"{so:.2f}", fuente])
            w.writerow(["b_dS_nodo", grp, etq, f"{e['b']['b_n']['media']:.3f}", "", "", f"{lo_b:.1f}-{hi_b:.1f}", fuente])
            for n, v, ob in zip(("superficie", "5 m", "10 m"), cu, (OBS_C["sup"], OBS_C["m5"], OBS_C["m10"])): w.writerow([f"c_corriente_{n}", grp, etq, f"{v:.2f}", "", "", ob, "runs (V_n estacion 1, cm/s)"])
        for etq, blk in (("bahia completa", W), ("interior > 200 m", I)):
            for k, nom in (("fria", "nov-mar"), ("calida", "jun-sep")): w.writerow(["d_landsat", etq, nom, blk[k][1], blk[k][2], blk[k][3], "", f"resultados/landsat_{'termico' if etq.startswith('bahia') else 'interior'}.txt (n={int(blk[k][0])})"])
        for k, nom, v in (("fria", "nov-mar", M[0]), ("calida", "jun-sep", M[1])): w.writerow(["d_landsat", "modelo con calor 2016", nom, v, "", "", "", "resultados/landsat_termico.txt"])
    print("ok", out / "fig_jica_comparison_v2.png")


if __name__ == "__main__": main()
