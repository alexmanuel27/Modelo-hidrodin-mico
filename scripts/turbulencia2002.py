#!/usr/bin/env python3
"""X1b, el cierre turbulento en el caso de 2002 (docs/protocolo_turbulencia2002.md; lectura fijada y commiteada ANTES de generar).
X1 (mezcla2002) mostro que el minimo de mezcla no actua. Aqui: (d) techo del cierre GLS x0,1 (DIFFMAX 1e-3) y (e) cota sin cierre
(itur 0: viscosidad 1e-3 y difusividad 1e-6 constantes). (e) decide si la mezcla turbulenta PUEDE explicar la estratificacion que falta;
(d) dice si un recorte plausible del cierre basta.
  python scripts/turbulencia2002.py            -> resultados/turbulencia2002.txt
  python scripts/turbulencia2002.py --prueba"""
import csv, sys
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
from mezcla2002 import lectura          # misma regla: >= 3,7 EXPLICA; 1,85-3,7 PARCIAL; < 1,85 NO PRINCIPAL; NaN NO EVALUABLE
R = RAIZ / "runs"
CASOS = [("base (dos2002/m0002)", R / "dos2002" / "m0002"), ("(d) techo x0,1 (DIFFMAX 1e-3)", R / "turbulencia2002" / "m0000"),
         ("(e) sin cierre (dfv 1e-3, dfh 1e-6)", R / "turbulencia2002" / "m0001")]
TEXTO = {  # escrito antes de las corridas; (e) = cota, (d) = recorte del cierre
    "e": {"MEZCLA EXPLICA": "Sin mezcla turbulenta de sal el modelo estratifica como lo observado: la mezcla vertical basta para explicar la estratificacion que falta.",
          "MEZCLA PARCIAL": "Sin mezcla turbulenta de sal la estratificacion sube pero no llega a la observada: la mezcla explica una parte; el resto es agua dulce que falta, el contorno o difusion numerica.",
          "MEZCLA NO PRINCIPAL": "Ni quitando casi toda la mezcla turbulenta de sal aparece la estratificacion: la mezcla turbulenta no es la causa principal; quedan el agua dulce que falta, el contorno o la difusion numerica vertical.",
          "NO EVALUABLE": "La cota sin cierre turbulento no es evaluable."},
    "d": {"MEZCLA EXPLICA": "Con el techo del cierre a la decima parte el modelo ya estratifica como lo observado: el cierre GLS, tal como esta configurado, mezcla de mas.",
          "MEZCLA PARCIAL": "Con el techo del cierre a la decima parte la estratificacion sube por encima del umbral de contradiccion pero no llega a la observada: el cierre mezcla algo de mas.",
          "MEZCLA NO PRINCIPAL": "Recortar el techo del cierre a la decima parte no hace aparecer la estratificacion.",
          "NO EVALUABLE": "El recorte del cierre no es evaluable."}}


def evalua_caso(r, mes_k, suf, o, mes, med):
    from dos2002 import evalua, s_fases
    if (r / "NO_EVALUABLE").exists(): return None, (r / "NO_EVALUABLE").read_text().strip()
    p = r / f"jica_2002_{mes_k}{suf}.npz"
    if not p.exists(): return None, "pendiente"
    z = np.load(p); return (evalua(z, o, mes, med), s_fases(z)), ""


def main():
    from dos2002 import s_obs, VENT
    from jica_compara_modelo import observado
    from salinidad_faseII import veredicto_c, OBS_C
    o = observado(); L = []
    P = list(csv.DictReader(open(RAIZ / "resultados" / "jica_sal_superficie_704.csv")))
    med = float(np.nanmedian([(float(f["S_creciente_nodo"]) + float(f["S_bajamar_nodo"])) / 2 for f in P]))
    L += ["X1b, el cierre turbulento en el caso de 2002 (docs/protocolo_turbulencia2002.md). Base: rios + drenes + escorrentia ERA5, rios en capa superior, calor."]
    final = {}
    for mes_k in ("dic", "oct"):
        mes = VENT[mes_k][0]; cr, ba = o[(mes, "creciente", "superficie")], o[(mes, "bajamar", "superficie")]
        L += [f"--- {mes} ({'DECIDE' if mes_k == 'dic' else 'informativo, misma regla'}); observado S11 {s_obs(o, mes):.2f}"]
        for etq, suf in (("principal", ""), ("sensibilidad", "_s")):
            lv = {}
            for (nom, r), clave in zip(CASOS, (None, "d", "e")):
                res, motivo = evalua_caso(r, mes_k, suf, o, mes, med)
                if res is None:
                    L += [f"  [{etq}] {nom}: {motivo}"]
                    if clave and motivo != "pendiente": lv[clave] = "NO EVALUABLE"
                    continue
                e, (c, b) = res; ds = e["b"]["b_n"]["media"]; lo = e["rango"][0]; ok = np.isfinite(e["s11"]) and np.isfinite(ds)
                L += [f"  [{etq}] {nom}: S11 {e['s11']:.2f} (cr {c:.2f}, ba {b:.2f}); cierre {e['cierre']:+.3f} -> {e['lect']}; (b) dS nodo {ds:+.2f}, 300 m {e['b']['b_r']['media']:+.2f} -> {e['vb'].split(' ')[0]}" if ok else f"  [{etq}] {nom}: NaN -> no evaluable"]
                if clave: lv[clave] = lectura(ds if ok else None, lo)
            if len(lv) < 2: L += [f"  [{etq}] lectura pendiente"]; continue
            L += [f"  [{etq}] (e) cota sin cierre -> {lv['e']}; (d) techo x0,1 -> {lv['d']}"]
            if etq == "principal": final[mes_k] = lv
            elif mes_k in final and lv != final[mes_k]: L += [f"  sensible a la ventana: con la de sensibilidad (e) {lv['e']}, (d) {lv['d']}"]
    L += ["(c) correntimetro, estacion 1, diciembre (tabla 4.20; informativo, regla de la fase II):"]
    for nom, r in CASOS:
        p = r / "jica_2002_dic.npz"
        if not p.exists() or (r / "NO_EVALUABLE").exists(): continue
        z = np.load(p); ni = list(z["niveles"]); V = z["V_n"][:, 0, :]; prof = float(z["prof_nodo_m"][0])
        U = {n: float(np.nanmean(V[:, ni.index(n)])) * 100 for n in ("sup", "m5", "m10")}
        rr = [U[n] / OBS_C[n] if not (n == "m10" and prof < 10) else np.nan for n in ("sup", "m5", "m10")]
        L += [f"  {nom}: sup {U['sup']:.1f}, 5 m {U['m5']:.1f}, 10 m {U['m10']:.1f} cm/s; r = " + ", ".join(f"{x:.2f}" for x in rr) + f" -> {veredicto_c(rr)}"]
    if "dic" in final:
        L += [f"LECTURA 2002-12: (e) {final['dic']['e']}; (d) {final['dic']['d']}", f"TEXTO FIJADO (e): {TEXTO['e'][final['dic']['e']]}", f"TEXTO FIJADO (d): {TEXTO['d'][final['dic']['d']]}"]
    t = "\n".join(L); print(t); (RAIZ / "resultados" / "turbulencia2002.txt").write_text(t + "\n")


def prueba():
    assert set(TEXTO["e"]) == set(TEXTO["d"]) == {"MEZCLA EXPLICA", "MEZCLA PARCIAL", "MEZCLA NO PRINCIPAL", "NO EVALUABLE"}
    assert lectura(3.8, 3.7) == "MEZCLA EXPLICA" and lectura(2.0, 3.7) == "MEZCLA PARCIAL" and lectura(1.0, 3.7) == "MEZCLA NO PRINCIPAL"
    print("prueba ok")


if __name__ == "__main__":
    prueba() if "--prueba" in sys.argv else main()
