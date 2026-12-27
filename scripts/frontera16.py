#!/usr/bin/env python3
"""16 pares (m0000-m0015) con la frontera relajada (docs/protocolo_frontera16.md; lectura commiteada ANTES de generar).
runs/frontera16: m0000-m0015 sin calor, m0016-m0031 los mismos con calor. Originales: runs/conjunto y runs/conjunto_calor.
  python scripts/frontera16.py            -> resultados/frontera16.{txt,csv}
  python scripts/frontera16.py --prueba"""
import csv, json, sys
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent; R = RAIZ / "runs"
N, TOL, MIN_VALIDOS = 16, 0.5, 14


def ic_mediana(x):
    rng = np.random.default_rng(20261227)
    return np.percentile(np.median(np.asarray(x)[rng.integers(0, len(x), (20000, len(x)))], axis=1), [2.5, 97.5])


def lectura(cambio):
    """cambio = aumento con la frontera nueva - aumento original, por par valido."""
    if len(cambio) < MIN_VALIDOS: return "NO EVALUABLE"
    lo, hi = ic_mediana(cambio)
    if lo > -TOL and hi < TOL: return "NO CAMBIA EL TAMANO"
    if lo >= TOL or hi <= -TOL: return "CAMBIA EL TAMANO"
    return "NO CONCLUYENTE"


def ancho(x): return float(np.subtract(*np.percentile(x, [95, 5])))


def main():
    filas, L, falta = [], ["16 pares con otra frontera (docs/protocolo_frontera16.md)"], []
    for i in range(N):
        rs = [R / "conjunto" / f"m{i:04d}", R / "conjunto_calor" / f"m{i:04d}", R / "frontera16" / f"m{i:04d}", R / "frontera16" / f"m{i + N:04d}"]
        if not all((r / "resumen.json").exists() for r in rs): falta.append(i); continue
        o, oc, n, nc = (json.loads((r / "resumen.json").read_text()) for r in rs); e = lambda j, z="bahia": j["edad_media_d_" + z]
        ok = all(b["dias"] == 120 and not b["nan"] and b["vmax"] < 3 and b["vmax"] < a["vmax"] / 2 for a, b in ((o, n), (oc, nc)))
        orden = lambda j: int(e(j, "canal") < e(j, "cuenca") < e(j, "Guasabacoa") < e(j, "Atares"))
        filas.append(dict(miembro=i, valido=int(ok), vmax_orig=o["vmax"], vmax_orig_calor=oc["vmax"], vmax_nueva=n["vmax"], vmax_nueva_calor=nc["vmax"],
                          control_orig=e(o), calor_orig=e(oc), control_nueva=e(n), calor_nueva=e(nc), aumento_orig=e(oc) - e(o), aumento_nueva=e(nc) - e(n), cambio=e(nc) - e(n) - e(oc) + e(o),
                          At_canal_orig=e(o, "Atares") - e(o, "canal"), At_canal_orig_calor=e(oc, "Atares") - e(oc, "canal"), At_canal_nueva=e(n, "Atares") - e(n, "canal"), At_canal_nueva_calor=e(nc, "Atares") - e(nc, "canal"),
                          C1_orig=orden(o), C1_orig_calor=orden(oc), C1_nueva=orden(n), C1_nueva_calor=orden(nc), deriva_nueva_calor=nc["deriva_edad_bahia_d_por_d"]))
    if falta: L += [f"pendientes {len(falta)} de {N} pares: {falta} (sin lectura hasta tenerlos todos)"]
    elif filas:
        for nom, f in (("validos", [x for x in filas if x["valido"]]), ("todos (informativo)", filas)):
            if not f: continue
            c = lambda k: np.array([x[k] for x in f]); m, (lo, hi) = np.median(c("cambio")), ic_mediana(c("cambio"))
            L += [f"[{nom}] n {len(f)}: aumentan la edad {int((c('aumento_nueva') > 0).sum())}/{len(f)}; aumento mediano {np.median(c('aumento_orig')):.2f} -> {np.median(c('aumento_nueva')):.2f} d; "
                  f"cambio mediano por par {m:+.2f} d (IC 95 % {lo:+.2f} a {hi:+.2f}; min {c('cambio').min():+.2f}, max {c('cambio').max():+.2f}; suben {int((c('cambio') > 0).sum())})",
                  f"    aumento / P5-P95 de los controles: {np.median(c('aumento_orig')) / ancho(c('control_orig')):.2f} -> {np.median(c('aumento_nueva')) / ancho(c('control_nueva')):.2f} (anchos {ancho(c('control_orig')):.2f} -> {ancho(c('control_nueva')):.2f} d); cambio mediano del control {np.median(c('control_nueva') - c('control_orig')):+.2f} d, con calor {np.median(c('calor_nueva') - c('calor_orig')):+.2f} d",
                  f"    Atares mas vieja que el canal: {int((c('At_canal_nueva') > 0).sum())}/{len(f)} sin calor, {int((c('At_canal_nueva_calor') > 0).sum())}/{len(f)} con calor; C1 con calor {int(c('C1_orig_calor').sum())} -> {int(c('C1_nueva_calor').sum())}"]
            if nom == "validos": L += [f"LECTURA: {lectura(c('cambio'))}; signo {'se mantiene en todos' if (c('aumento_nueva') > 0).all() else 'NO se mantiene en todos'}"]
    t = "\n".join(L); print(t)
    if falta: return
    (RAIZ / "resultados" / "frontera16.txt").write_text(t + "\n")
    with open(RAIZ / "resultados" / "frontera16.csv", "w", newline="") as s:
        w = csv.DictWriter(s, filas[0]); w.writeheader(); w.writerows({k: f"{v:.3f}" if isinstance(v, float) else v for k, v in f.items()} for f in filas)


def prueba():
    r = np.random.default_rng(0).normal(0, 0.1, N)
    assert lectura(r) == "NO CAMBIA EL TAMANO" and lectura(r + 2) == lectura(r - 2) == "CAMBIA EL TAMANO"
    assert lectura(np.r_[r[:8], r[8:] + 2]) == "NO CONCLUYENTE" and lectura(r[:13]) == "NO EVALUABLE"
    print("autoprueba frontera16: ok")


if __name__ == "__main__":
    prueba() if "--prueba" in sys.argv else main()
