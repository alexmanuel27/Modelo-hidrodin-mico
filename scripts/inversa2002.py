#!/usr/bin/env python3
"""Prueba inversa de 2002 (docs/protocolo_inversa2002.md; lectura fijada y commiteada ANTES de generar las corridas).
Pregunta: que caudal de agua dulce reproduce a la vez S11 y la estratificacion (b) de diciembre de 2002, y si un mismo caudal
ajusta las dos (faltan aportes) o la superficie se endulza sin que aparezca la estratificacion (el modelo mezcla de mas).
Casos: runs/dos2002/m0002 (rios + drenes S4-S6 + escorrentia ERA5, QFAC 1) y runs/inversa2002/m000{0,1,2} (lo mismo con QFAC 2, 4, 8
sobre rios y drenes; la escorrentia no se escala). Caudal de cada caso = media temporal de la suma de vsource.th.
  python scripts/inversa2002.py            -> resultados/inversa2002.txt
  python scripts/inversa2002.py --prueba"""
import json, sys
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

# Usar una sola familia de resultados, nunca mezclar corridas locales y archivadas.
BASE = RAIZ / "runs" if (RAIZ / "runs" / "dos2002" / "m0002" / "vsource.th").is_file() else RAIZ / "resultados"
CASOS = [(1, BASE / "dos2002" / "m0002")] + [(k, BASE / "inversa2002" / f"m000{i}") for i, k in enumerate((2, 4, 8))]
P5_704, P95_704, Q_2016 = 5.43, 10.74, 2.141          # P5-P95 de la edad de la bahia de los 704 (resultados/jica_caudales_extra.txt); caudal de la tabla 4.8 (miembro central 2016)
DERIVA_EQ = 0.05                                     # d/d, el criterio de equilibrio de los 704
ORDEN = ["NO ALCANZA", "MEZCLA", "APORTES Y MEZCLA", "APORTES"]


def q_medio(run):
    v = np.loadtxt(Path(run) / "vsource.th", ndmin=2); return float(v[:, 1:].sum(1).mean())


def cruce(x, y, y0):
    """Primer x (interpolando en ln x) donde la serie y alcanza y0; None si no lo alcanza en el rango simulado."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    for i in range(len(x) - 1):
        a, b = y[i] - y0, y[i + 1] - y0
        if a == 0: return float(x[i])
        if a * b < 0: f = a / (a - b); return float(np.exp(np.log(x[i]) + f * (np.log(x[i + 1]) - np.log(x[i]))))
    return float(x[-1]) if y[-1] == y0 else None


def interp(x, y, xq): return float(np.interp(np.log(xq), np.log(np.asarray(x, float)), np.asarray(y, float)))


def lectura(qs, ds_qs, b_lo):
    """qs = caudal al que S11 llega al observado; ds_qs = dS (b) a ese caudal; b_lo = limite inferior del rango observado (dic 3,7)."""
    if qs is None: return "NO ALCANZA"
    if ds_qs >= b_lo: return "APORTES"
    if ds_qs >= b_lo / 2: return "APORTES Y MEZCLA"     # b_lo/2 = umbral de CONTRADICE de las reglas A1 (dic 1,85)
    return "MEZCLA"


def main():
    from dos2002 import evalua, s_obs, VENT
    from jica_compara_modelo import observado
    from salinidad_faseII import veredicto_c, OBS_C
    import csv
    o = observado(); L = []
    P = list(csv.DictReader(open(RAIZ / "resultados" / "jica_sal_superficie_704.csv")))
    med = float(np.nanmedian([(float(f["S_creciente_nodo"]) + float(f["S_bajamar_nodo"])) / 2 for f in P]))
    hay = [(k, r) for k, r in CASOS if (r / "vsource.th").exists()]
    if BASE == RAIZ / "resultados":
        for _, case in CASOS:
            for name in ("vsource.th", "resumen.json", "jica_2002_dic.npz", "jica_2002_dic_s.npz",
                         "jica_2002_oct.npz", "jica_2002_oct_s.npz"):
                if not (case / name).is_file():
                    raise FileNotFoundError(case / name)
    Q = {k: q_medio(r) for k, r in hay}
    L += ["Prueba inversa 2002 (docs/protocolo_inversa2002.md). Caudal medio de agua dulce por caso (suma de vsource.th):"]
    L += [f"  QFAC {k}: {Q[k]:.2f} m3/s ({r.relative_to(RAIZ)})" for k, r in hay]
    final = {}
    for mes_k, (mes, vp, vs) in (("dic", VENT["dic"]), ("oct", VENT["oct"])):
        L += [f"--- {mes} ({'DECIDE' if mes_k == 'dic' else 'informativo, misma regla'}); observado S11 {s_obs(o, mes):.2f}"]
        lect = {}
        for etq, suf in (("principal", ""), ("sensibilidad", "_s")):
            fil = []
            for k, r in hay:
                p = r / f"jica_2002_{mes_k}{suf}.npz"
                if p.exists(): fil.append((Q[k], k, evalua(np.load(p), o, mes, med)))
            if len(fil) < 2: L += [f"  [{etq}] pendiente ({len(fil)} casos)"]; continue
            fil.sort(); q = [f[0] for f in fil]; s = [f[2]["s11"] for f in fil]; ds = [f[2]["b"]["b_n"]["media"] for f in fil]; lo = fil[0][2]["rango"][0]
            for qq, k, e in fil:
                L += [f"  [{etq}] QFAC {k} ({qq:.2f} m3/s): S11 {e['s11']:.2f}; cierre {e['cierre']:+.3f} -> {e['lect']}; (b) dS nodo {e['b']['b_n']['media']:+.2f}, 300 m {e['b']['b_r']['media']:+.2f} -> {e['vb'].split(' ')[0]}"]
            mono = all(np.diff(s) < 0) and all(np.diff(ds) > 0)
            qs = cruce(q, s, s_obs(o, mes)); qd = cruce(q, ds, lo)
            dsq = interp(q, ds, qs) if qs else float("nan")
            lect[etq] = lectura(qs, dsq, lo)
            if mes_k == "dic" and etq == "principal": final["qs_dic"] = qs
            L += [f"  [{etq}] monotono (S11 baja y dS sube con el caudal): {'si' if mono else 'NO'}; "
                  + (f"S11 llega a {s_obs(o, mes):.2f} con {qs:.1f} m3/s (x{qs / Q[1]:.1f} del caso de 2002, x{qs / Q_2016:.1f} de la tabla 4.8); dS a ese caudal {dsq:+.2f}" if qs else f"S11 no llega a {s_obs(o, mes):.2f} ni con {q[-1]:.1f} m3/s (minimo {min(s):.2f})")
                  + (f"; dS llega a {lo:.1f} con {qd:.1f} m3/s" if qd else f"; dS no llega a {lo:.1f} (maximo {max(ds):+.2f})")
                  + (f"; cociente Q(dS)/Q(S11) = {qd / qs:.2f}" if qs and qd else "") + f" -> {lect[etq]}"]
        if "principal" in lect:
            final[mes_k] = lect["principal"]
            L += [f"  LECTURA {mes}: {lect['principal']}" + (f" (sensible a la ventana: con la de sensibilidad {lect['sensibilidad']})" if lect.get("sensibilidad", lect["principal"]) != lect["principal"] else "")]
    L += ["(c) correntimetro, estacion 1, diciembre (tabla 4.20; informativo, regla de la fase II: confirma 0,5 <= r <= 2 en todos los niveles, contradice < 0,25 o > 4):"]
    for k, r in hay:
        p = r / "jica_2002_dic.npz"
        if not p.exists(): continue
        z = np.load(p); ni = list(z["niveles"]); V = z["V_n"][:, 0, :]; prof = float(z["prof_nodo_m"][0])
        U = {n: float(np.nanmean(V[:, ni.index(n)])) * 100 for n in ("sup", "m5", "m10")}
        rr = [U[n] / OBS_C[n] if not (n == "m10" and prof < 10) else np.nan for n in ("sup", "m5", "m10")]
        L += [f"  QFAC {k}: sup {U['sup']:.1f}, 5 m {U['m5']:.1f}, 10 m {U['m10']:.1f} cm/s (obs {OBS_C['sup']}, {OBS_C['m5']}, {OBS_C['m10']}); r = " + ", ".join(f"{x:.2f}" for x in rr) + f" -> {veredicto_c(rr)}"]
    L += ["Edad de la bahia (ultimos 30 d; informativo, sin veredicto; con calor, como dos2002):"]
    E = []
    for k, r in hay:
        p = r / "resumen.json"
        if p.exists():
            j = json.loads(p.read_text()); E.append((Q[k], j["edad_media_d_bahia"], j.get("deriva_edad_bahia_d_por_d", float("nan"))))
            L += [f"  QFAC {k}: {j['edad_media_d_bahia']:.2f} d, deriva {E[-1][2]:+.3f} d/d{' (no estacionaria)' if abs(E[-1][2]) > DERIVA_EQ else ''}, equilibrio ajustado {j.get('edad_equilibrio_d_bahia', float('nan')):.2f} d"]
    if final.get("qs_dic") and len(E) >= 2:
        e = sorted(E); L += [f"  edad interpolada al caudal que ajusta S11 en diciembre ({final['qs_dic']:.1f} m3/s): {interp([x[0] for x in e], [x[1] for x in e], final['qs_dic']):.2f} d"
                             + (" (alguno de los casos vecinos no es estacionario: no usar como cifra)" if any(abs(x[2]) > DERIVA_EQ for x in e) else "")]
    if final.get("dic") in ("APORTES", "APORTES Y MEZCLA"):
        L += ["PASO 2 (preregistrado): miembro central 2016 sin calor, como los 704, con el caudal que ajusta S11 en diciembre; su edad se compara con el P5-P95 de los 704 "
              f"({P5_704}-{P95_704} d). Comando en el protocolo; QFAC_2016 = Q(S11) / {Q_2016}."]
    elif "dic" in final:
        L += ["PASO 2: no se corre (la lectura de diciembre no es APORTES ni APORTES Y MEZCLA)."]
    t = "\n".join(L); print(t); (RAIZ / "resultados" / "inversa2002.txt").write_text(t + "\n")


def prueba():
    q = [4.7, 8.4, 15.6, 30.2]
    assert cruce(q, [34.2, 33.0, 31.5, 30.0], 31.25) is not None and 15.6 < cruce(q, [34.2, 33.0, 31.5, 30.0], 31.25) < 30.2
    assert cruce(q, [34.2, 34.0, 33.8, 33.7], 31.25) is None
    assert abs(interp([1, 4], [0, 2], 2) - 1.0) < 1e-12
    assert lectura(None, 0, 3.7) == "NO ALCANZA" and lectura(20, 4.0, 3.7) == "APORTES" and lectura(20, 2.0, 3.7) == "APORTES Y MEZCLA" and lectura(20, 1.0, 3.7) == "MEZCLA"
    print("prueba ok")


if __name__ == "__main__":
    prueba() if "--prueba" in sys.argv else main()
