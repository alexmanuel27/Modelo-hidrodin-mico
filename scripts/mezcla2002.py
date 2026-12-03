#!/usr/bin/env python3
"""X1, menos mezcla en el caso de 2002 (docs/protocolo_mezcla2002.md; lectura fijada y commiteada ANTES de generar las corridas).
Pregunta: si con menos mezcla (difusividad y viscosidad minimas x0,1, o transporte horizontal WENO) aparece la estratificacion
de diciembre de 2002 que el modelo no reproduce (dS observado 3,7-5,5; base 0,99).
Casos: runs/dos2002/m0002 (base) y runs/mezcla2002/m000{0,1,2} = (a) DIFFMIN 1e-7, (b) itr_met 4 con h_tvd 1 m, (c) = (a) con QFAC 4;
referencia de (c): runs/inversa2002/m0001 (QFAC 4 con la mezcla de base).
  python scripts/mezcla2002.py            -> resultados/mezcla2002.txt
  python scripts/mezcla2002.py --prueba"""
import csv, sys
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
R = RAIZ / "runs"
CASOS = [("base (dos2002/m0002)", R / "dos2002" / "m0002"), ("(a) DIFFMIN 1e-7", R / "mezcla2002" / "m0000"),
         ("(b) WENO, h_tvd 1 m", R / "mezcla2002" / "m0001"), ("(c) DIFFMIN 1e-7, QFAC 4", R / "mezcla2002" / "m0002"),
         ("ref. (c): QFAC 4, mezcla de base (inversa2002/m0001)", R / "inversa2002" / "m0001")]
DECIDEN = ("(a) DIFFMIN 1e-7", "(b) WENO, h_tvd 1 m")
ORDEN = ["NO EVALUABLE", "MEZCLA NO PRINCIPAL", "MEZCLA PARCIAL", "MEZCLA EXPLICA"]
TEXTO = {"MEZCLA EXPLICA": "Con menos mezcla el modelo reproduce la estratificacion observada: la mezcla del modelo es la causa principal del desajuste vertical.",
         "MEZCLA PARCIAL": "Con menos mezcla la estratificacion sube pero no llega a la observada: la mezcla explica una parte; quedan el inventario de agua dulce o el contorno.",
         "MEZCLA NO PRINCIPAL": "Ni con difusividad y viscosidad minimas x0,1 ni con transporte WENO aparece la estratificacion: la mezcla del modelo no es la causa principal; quedan el inventario de agua dulce o el contorno.",
         "NO EVALUABLE": "Ninguna de las dos variantes (a) y (b) es evaluable."}


def lectura(ds, b_lo):
    """dS (b) por nodo de una variante; b_lo = limite inferior observado (dic 3,7); b_lo/2 = umbral de CONTRADICE de A1 (1,85)."""
    if ds is None or not np.isfinite(ds): return "NO EVALUABLE"
    return "MEZCLA EXPLICA" if ds >= b_lo else "MEZCLA PARCIAL" if ds >= b_lo / 2 else "MEZCLA NO PRINCIPAL"


def combina(lects):
    """La lectura de X1 es la mas fuerte de (a) y (b): basta con que una de las dos formas de quitar mezcla haga aparecer la estratificacion."""
    return max(lects, key=ORDEN.index)


def main():
    from dos2002 import evalua, s_obs, s_fases, VENT
    from jica_compara_modelo import observado
    from salinidad_faseII import veredicto_c, OBS_C
    o = observado(); L = []
    P = list(csv.DictReader(open(RAIZ / "resultados" / "jica_sal_superficie_704.csv")))
    med = float(np.nanmedian([(float(f["S_creciente_nodo"]) + float(f["S_bajamar_nodo"])) / 2 for f in P]))
    L += ["X1, menos mezcla en el caso de 2002 (docs/protocolo_mezcla2002.md). Base: rios + drenes + escorrentia ERA5, rios en capa superior, calor."]
    final = {}
    for mes_k in ("dic", "oct"):
        mes = VENT[mes_k][0]; cr, ba = o[(mes, "creciente", "superficie")], o[(mes, "bajamar", "superficie")]
        L += [f"--- {mes} ({'DECIDE' if mes_k == 'dic' else 'informativo, misma regla'}); observado S11 {s_obs(o, mes):.2f} (creciente {cr[0]} +- {cr[1]}, bajamar {ba[0]} +- {ba[1]})"]
        lect = {}
        for etq, suf in (("principal", ""), ("sensibilidad", "_s")):
            lv = []
            for nom, r in CASOS:
                p = r / f"jica_2002_{mes_k}{suf}.npz"
                if (r / "NO_EVALUABLE").exists():   # corrida que se para o da NaN: Alex deja el fichero con la causa (protocolo, 3)
                    L += [f"  [{etq}] {nom}: no evaluable ({(r / 'NO_EVALUABLE').read_text().strip()})"]; lv += [("NO EVALUABLE", nom)] if nom in DECIDEN else []; continue
                if not p.exists(): L += [f"  [{etq}] {nom}: pendiente (falta {p.relative_to(RAIZ)})"]; continue
                z = np.load(p); e = evalua(z, o, mes, med); c, b = s_fases(z); ds = e["b"]["b_n"]["media"]; lo = e["rango"][0]
                ok = np.isfinite(e["s11"]) and np.isfinite(ds)
                dentro = f"cr {'dentro' if abs(c - cr[0]) <= cr[1] else 'fuera'}, ba {'dentro' if abs(b - ba[0]) <= ba[1] else 'fuera'} de +-1 DE"
                L += [f"  [{etq}] {nom}: S11 {e['s11']:.2f} ({dentro}); cierre {e['cierre']:+.3f} -> {e['lect']}; (b) dS nodo {ds:+.2f}, 300 m {e['b']['b_r']['media']:+.2f} -> {e['vb'].split(' ')[0]}" if ok
                      else f"  [{etq}] {nom}: NaN -> no evaluable"]
                if nom in DECIDEN: lv.append((lectura(ds if ok else None, lo), nom))
            if len(lv) < len(DECIDEN): L += [f"  [{etq}] lectura pendiente: faltan extracciones de (a) o (b)"]; continue
            if lv:
                lect[etq] = combina([x[0] for x in lv])
                L += [f"  [{etq}] lectura por variante: " + "; ".join(f"{n} -> {x}" for x, n in lv) + f"  => {lect[etq]}"]
        if "principal" in lect:
            final[mes_k] = lect["principal"]
            L += [f"  LECTURA {mes}: {lect['principal']}" + (f" (sensible a la ventana: con la de sensibilidad {lect['sensibilidad']})" if lect.get("sensibilidad", lect["principal"]) != lect["principal"] else "")]
    L += ["(c) correntimetro, estacion 1, diciembre (tabla 4.20; informativo, regla de la fase II):"]
    for nom, r in CASOS:
        p = r / "jica_2002_dic.npz"
        if not p.exists(): continue
        z = np.load(p); ni = list(z["niveles"]); V = z["V_n"][:, 0, :]; prof = float(z["prof_nodo_m"][0])
        U = {n: float(np.nanmean(V[:, ni.index(n)])) * 100 for n in ("sup", "m5", "m10")}
        rr = [U[n] / OBS_C[n] if not (n == "m10" and prof < 10) else np.nan for n in ("sup", "m5", "m10")]
        L += [f"  {nom}: sup {U['sup']:.1f}, 5 m {U['m5']:.1f}, 10 m {U['m10']:.1f} cm/s; r = " + ", ".join(f"{x:.2f}" for x in rr) + f" -> {veredicto_c(rr)}"]
    if "dic" in final: L += [f"TEXTO FIJADO ({final['dic']}): {TEXTO[final['dic']]}"]
    t = "\n".join(L); print(t); (RAIZ / "resultados" / "mezcla2002.txt").write_text(t + "\n")


def prueba():
    assert lectura(4.0, 3.7) == "MEZCLA EXPLICA" and lectura(3.7, 3.7) == "MEZCLA EXPLICA"
    assert lectura(2.0, 3.7) == "MEZCLA PARCIAL" and lectura(1.85, 3.7) == "MEZCLA PARCIAL" and lectura(1.2, 3.7) == "MEZCLA NO PRINCIPAL"
    assert lectura(float("nan"), 3.7) == "NO EVALUABLE" and lectura(None, 3.7) == "NO EVALUABLE"
    assert combina(["MEZCLA NO PRINCIPAL", "MEZCLA PARCIAL"]) == "MEZCLA PARCIAL" and combina(["NO EVALUABLE", "MEZCLA NO PRINCIPAL"]) == "MEZCLA NO PRINCIPAL"
    print("prueba ok")


if __name__ == "__main__":
    prueba() if "--prueba" in sys.argv else main()
