"""X2: salinidad del mar frente a la bocana en 2002 (GLORYS12V1) y fraccion del hueco que explicaria un contorno a ese valor.

Lectura fijada en docs/protocolo_glorys2002.md antes de descargar ningun dato.
Uso: python scripts/glorys2002.py datos/forzamiento/glorys/glorys_bocana_2002.nc   -> resultados/glorys_2002.txt
     python scripts/glorys2002.py --prueba                                          (autoprueba de la lectura, sin datos)
"""
import sys
import numpy as np

HUECO, HUECO_2002, S_BORDE = 4.12, 34.23 - 31.25, 36.0      # hueco oficial (mediana 704); el que queda en dos2002/m0002; borde del modelo
ZMAX = 15.0                                                  # m: profundidad del canal en la estacion 1 (13,6 m) redondeada


def lectura(f):
    if f < 0.10: return "CONTORNO NO EXPLICA"
    if f <= 0.25: return "CONTORNO MENOR"
    return "CONTORNO IMPORTANTE"


def prueba():
    assert lectura(-0.05) == lectura(0.0) == lectura(0.099) == "CONTORNO NO EXPLICA"
    assert lectura(0.10) == lectura(0.25) == "CONTORNO MENOR"
    assert lectura(0.2501) == lectura(0.9) == "CONTORNO IMPORTANTE"
    assert abs(media_vertical(np.array([35.0, 35.0, 36.0]), np.array([0.5, 5.0, 15.0])) - (35 * 4.5 + 35.5 * 10) / 14.5) < 1e-9
    print("autoprueba ok")


def media_vertical(perfil, dep):
    """Media en la vertical entre el primer nivel y ZMAX, por trapecios (los niveles de GLORYS no son equidistantes)."""
    k = (dep <= ZMAX) & np.isfinite(perfil); p, d = perfil[k], dep[k]
    return float(np.sum((p[1:] + p[:-1]) / 2 * np.diff(d)) / (d[-1] - d[0]))


def main(ruta):
    import netCDF4 as nc
    z = nc.Dataset(ruta); s = np.ma.filled(z["so"][:].astype(float), np.nan)     # (t, prof, lat, lon)
    T = nc.num2date(z["time"][:], z["time"].units, only_use_cftime_datetimes=False); dep = np.asarray(z["depth"][:], float)
    mar = np.isfinite(s[0, 0]); perfil_t = np.nanmean(s[:, :, mar], axis=2)       # media horizontal de las celdas de mar, por dia y nivel
    vent = {"principal 10-20 dic": [t.month == 12 and 10 <= t.day <= 20 for t in T],
            "sensibilidad 1 sep-31 dic": [True] * len(T)}
    L = [f"X2 (docs/protocolo_glorys2002.md). GLORYS12V1 cmems_mod_glo_phy_my_0.083deg_P1D-m, {int(mar.sum())} celdas de mar de {mar.size}; "
         f"{len(T)} dias ({T[0]:%Y-%m-%d} a {T[-1]:%Y-%m-%d}); niveles {', '.join(f'{d:.1f}' for d in dep)} m",
         f"Metrica que decide: S_G = media 0-{ZMAX:g} m (trapecios) de la media horizontal; f = ({S_BORDE:g} - S_G) / {HUECO}; "
         f"f_2002 = ({S_BORDE:g} - S_G) / {HUECO_2002:.2f} (informativo)"]
    res = {}
    for nom, m in vent.items():
        p = np.nanmean(perfil_t[np.array(m)], axis=0); sg = media_vertical(p, dep); f = (S_BORDE - sg) / HUECO
        res[nom] = lectura(f)
        L += [f"  [{nom}] n {sum(m)} dias: S_G {sg:.3f}; superficie ({dep[0]:.1f} m) {p[0]:.3f}; f {f:+.3f} -> {lectura(f)}; "
              f"f_2002 {(S_BORDE - sg) / HUECO_2002:+.3f}; superficie: f {(S_BORDE - p[0]) / HUECO:+.3f} (informativo)"]
    sup = perfil_t[:, 0]
    L += ["Informativo: medias mensuales de superficie " + ", ".join(f"{n} {np.nanmean(sup[[t.month == k for t in T]]):.2f}" for n, k in (("sep", 9), ("oct", 10), ("nov", 11), ("dic", 12))),
          f"  min / max diario en superficie sep-dic {np.nanmin(sup):.2f} / {np.nanmax(sup):.2f}; JICA Caleta de San Lazaro 2001 superficie 36,00 (jun) y 36,10 (nov)"]
    pr, se = res["principal 10-20 dic"], res["sensibilidad 1 sep-31 dic"]
    L += [f"LECTURA X2: {pr}" + ("" if pr == se else f" (sensible a la ventana: la sensibilidad da {se})")]
    t = "\n".join(L); print(t); open("resultados/glorys_2002.txt", "w").write(t + "\n")


if __name__ == "__main__":
    prueba()
    if sys.argv[1:] and sys.argv[1] != "--prueba": main(sys.argv[1])
