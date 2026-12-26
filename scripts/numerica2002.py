#!/usr/bin/env python3
"""N1-N5 (numerica y reparto del agua dulce en 2002) y pares con otra frontera (docs/protocolo_numerica2002.md; lectura commiteada ANTES de generar).
  python scripts/numerica2002.py            -> resultados/numerica2002.{txt,csv}
  python scripts/numerica2002.py --prueba"""
import csv, json, re, sys
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
R = RAIZ / "runs"
CASOS = [("base", R / "dos2002" / "m0002")] + [(n, R / "numerica2002" / f"m{k:04d}") for n, k in (("N1", 0), ("N1b", 5), ("N2", 1), ("N3", 2), ("N3b", 7), ("N4", 3), ("N5", 4))]   # N1b: h_tvd 2; N3b: Shapiro 0,25 (reservas)
FRONT = [(23, 0), (46, 2)]                        # miembro del bloque A, carpeta sin calor en runs/frontera2016 (con calor: +1)
OBS_PATRON, MARGEN_N5, TOL_EDAD, N_TAREAS = 3.5, 0.5, 0.5, 10


def lectura(ds):
    if ds is None or not np.isfinite(ds): return "NO EVALUABLE"
    return "REPRODUCE" if ds >= 3.7 else "PARCIAL" if ds >= 1.85 else "NO ES LA CAUSA PRINCIPAL"


def elige_n5(ds):
    """ds: {caso: dS de diciembre principal}. N5 solo si N1 o N2 suben dS >= 0,5; se combina con el que mas suba de N1-N3."""
    sube = {k: ds[k] - ds["base"] for k in ("N1", "N1b", "N2", "N3", "N3b") if np.isfinite(ds.get(k, np.nan))}
    if max((sube.get(k, -9) for k in ("N1", "N1b", "N2"))) < MARGEN_N5 - 1e-9: return None
    return max(sube, key=sube.get)


def orden(j):
    c, b, g, a = (j["edad_media_d_" + z] for z in ("canal", "cuenca", "Guasabacoa", "Atares"))
    return a - c, bool(c < b < g < a), bool(min(g, a) > b)              # Atares - canal, C1, C4


def coste(r):
    """h-nucleo de los tramos completos (coste.txt de la carpeta del grupo)."""
    f = r.parent / "coste.txt"
    if not f.exists(): return np.nan
    s = [int(x) for x in re.findall(rf"^{int(r.name[1:])} \S+ tramo=\S+ segundos=(\d+) completo=si", f.read_text(), re.M)]
    return sum(s) * N_TAREAS / 3600 if s else np.nan


def zonas(z, zest):
    """S a 0,5 m por zona (4 Guasabacoa, 5 Atares), media de las dos fases: mismas estaciones y fases que dos2002.perfiles."""
    from jica_extrae_estaciones import fases
    return {n: float(np.mean([np.nanmean(z["S_n"][m][:, zest == k, 0]) for m in fases(z["t"], z["eta_bay"])])) for n, k in (("Guasabacoa", 4), ("Atares", 5))}


def main():
    from dos2002 import evalua, zonas_est, VENT
    from jica_compara_modelo import observado
    o, zest = observado(), zonas_est()
    P = list(csv.DictReader(open(RAIZ / "resultados" / "jica_sal_superficie_704.csv")))
    med = float(np.nanmedian([(float(f["S_creciente_nodo"]) + float(f["S_bajamar_nodo"])) / 2 for f in P]))
    L, filas, dsp = ["N1-N5 (docs/protocolo_numerica2002.md). Exploratorio. Base dos2002/m0002; decide 10-20 dic."], [], {}
    for nom, r in CASOS:
        if nom.endswith("b") and not (r / "resumen.json").exists() and not (r / "NO_EVALUABLE").exists(): continue        # reserva sin usar
        if (r / "NO_EVALUABLE").exists():
            m = (r / "NO_EVALUABLE").read_text().strip(); L += [f"{nom}: NO EVALUABLE ({m})"]; filas += [dict(caso=nom, ventana="", lectura="NO EVALUABLE", nota=m, coste_h_nucleo=f"{coste(r):.0f}")]; continue
        for mes_k, suf, etq in (("dic", "", "dic principal"), ("dic", "_s", "dic sensibilidad"), ("oct", "", "oct informativo")):
            p = r / f"jica_2002_{mes_k}{suf}.npz"
            if not p.exists(): L += [f"{nom} [{etq}]: pendiente"]; continue
            z = np.load(p); e = evalua(z, o, VENT[mes_k][0], med); ds = e["b"]["b_n"]["media"]; zo = zonas(z, zest); pat = zo["Guasabacoa"] - zo["Atares"]
            ni = list(z["niveles"]); u = [float(np.nanmean(z["V_n"][:, 0, ni.index(n)])) * 100 for n in ("sup", "m5", "m10")]
            f = dict(caso=nom, ventana=etq, dS=f"{ds:.2f}", dS_300m=f"{e['b']['b_r']['media']:.2f}", S11=f"{e['s11']:.2f}", cierre=f"{e['cierre']:.3f}", superficie=e["lect"], S_Atares=f"{zo['Atares']:.2f}",
                     S_Guasabacoa=f"{zo['Guasabacoa']:.2f}", Guas_menos_Atares=f"{pat:.2f}", patron="reproducido" if pat >= OBS_PATRON else "no reproducido", v_sup=f"{u[0]:.1f}", v_5m=f"{u[1]:.1f}", v_10m=f"{u[2]:.1f}")
            if etq == "dic principal":
                dsp[nom] = ds; j = json.loads((r / "resumen.json").read_text()); d, c1, c4 = orden(j)
                f |= dict(lectura=lectura(ds) if nom != "base" else "", Atares_menos_canal_d=f"{d:.2f}", C1=int(c1), C4=int(c4), deriva_d_d=f"{j['deriva_edad_bahia_d_por_d']:.3f}", coste_h_nucleo=f"{coste(r):.0f}", nota="NaN" if j["nan"] else "")
            elif etq == "dic sensibilidad": f["lectura"] = lectura(ds) if nom != "base" else ""
            filas.append(f); L += [f"{nom} [{etq}]: " + ", ".join(f"{k} {v}" for k, v in f.items() if k not in ("caso", "ventana") and v != "")]
    for nom in dsp:
        s = [f.get("lectura") for f in filas if f["caso"] == nom and f["ventana"].startswith("dic")]
        if len(set(s)) > 1: L += [f"{nom}: sensible a la ventana ({s[0]} / {s[1]})"]
    if {"base", "N1", "N2"} <= {f["caso"] for f in filas}: L += [f"N5: {'N4 + ' + elige_n5(dsp) if elige_n5(dsp) else 'no se corre (ni N1 ni N2 suben dS >= 0,5)'}"]
    for m, k in FRONT:
        rs = [R / "conjunto" / f"m{m:04d}", R / "conjunto_calor" / f"m{m:04d}", R / "frontera2016" / f"m{k:04d}", R / "frontera2016" / f"m{k + 1:04d}"]
        if any((r / "NO_EVALUABLE").exists() for r in rs): L += [f"frontera, miembro {m}: NO EVALUABLE"]; continue
        if not all((r / "resumen.json").exists() for r in rs): L += [f"frontera, miembro {m}: pendiente"]; continue
        j = [json.loads((r / "resumen.json").read_text()) for r in rs]; a, b, c, d = (x["edad_media_d_bahia"] for x in j); cambio = (d - c) - (b - a)
        ok = all(n["vmax"] < 3 and n["vmax"] < v["vmax"] / 2 for n, v in zip(j[2:], j[:2]))
        L += [f"frontera, miembro {m}: vmax {j[0]['vmax']:.2f}/{j[1]['vmax']:.2f} -> {j[2]['vmax']:.2f}/{j[3]['vmax']:.2f} m/s ({'baja: valida' if ok else 'NO baja lo pedido: NO EVALUABLE'}); aumento por calor {b - a:.2f} -> {d - c:.2f} d, cambio {cambio:+.2f} d"
              + ("" if not ok else " -> no afecta" if abs(cambio) < TOL_EDAD else " -> LA FRONTERA AFECTA") + f"; coste {coste(rs[2]) * 0.7 + coste(rs[3]) * 0.7:.0f} h-nucleo"]     # 7 tareas (3 escribas), no 10
    t = "\n".join(L); print(t); (RAIZ / "resultados" / "numerica2002.txt").write_text(t + "\n")
    campos = list(dict.fromkeys(k for f in filas for k in f))
    with open(RAIZ / "resultados" / "numerica2002.csv", "w", newline="") as fs:
        w = csv.DictWriter(fs, campos); w.writeheader(); w.writerows(filas)


def prueba():
    assert [lectura(x) for x in (3.7, 3.69, 1.85, 1.84, np.nan, None)] == ["REPRODUCE", "PARCIAL", "PARCIAL", "NO ES LA CAUSA PRINCIPAL", "NO EVALUABLE", "NO EVALUABLE"]
    assert elige_n5({"base": 1.0, "N1": 1.4, "N2": 1.2, "N3": 3.0}) is None                 # N3 solo no dispara N5
    assert elige_n5({"base": 1.0, "N1": 1.5, "N2": 1.2, "N3": 1.1}) == "N1" and elige_n5({"base": 1.0, "N1": np.nan, "N2": 1.6, "N3": 1.7}) == "N3"
    j = dict(zip(("edad_media_d_canal", "edad_media_d_cuenca", "edad_media_d_Guasabacoa", "edad_media_d_Atares"), (1, 2, 3, 4)))
    assert orden(j) == (3, True, True) and orden({**j, "edad_media_d_Atares": 1.5}) == (0.5, False, False)
    print("autoprueba numerica2002: ok")


if __name__ == "__main__":
    prueba() if "--prueba" in sys.argv else main()
