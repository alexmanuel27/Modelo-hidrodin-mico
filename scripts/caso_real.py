#!/usr/bin/env python3
"""Caso SCHISM con la malla real (09_malla.py) y la batimetria de un miembro del conjunto (08).

Marea FES2022b o EOT20 en el borde abierto (scripts/marea_fes2022.py, marea_eot20.py; MAREA=m2 -> M2 uniforme de prueba), viento ERA5,
3D barotropico, Coriolis activado por defecto, modulo AGE (edad del agua desde que sale del mar).

Uso:  python scripts/caso_real.py [dias]            (por defecto 2)
      variables: CASO (nombre), NCOR (1), NWS (2), CARTA (1887), ALFA (0), SEMILLA (-1 = sin campo aleatorio),
                 MAREA (fes | eot20 | m2; por defecto el primero cuyo datos/marea/<modelo>_habana.json exista),
                 parametros del conjunto: DATUM (m, 0), CD (0.0025), VFAC (x viento, 1), VROT (grados, 0),
                 MFAC (x amplitud de marea, 1), SALIDA_H (horas entre salidas, 1), RUNDIR (carpeta del caso),
                 RIOS (1 = rios + modelo baroclinico por salinidad; 0), QFAC (x caudal de los rios, 1),
                 pruebas de robustez: CALOR (1 = flujo de calor aire-mar ERA5, ihconsv=1; 0), TURB (cierre GLS: KL | KE),
                 NIVELES (niveles S, 16), DIFFMIN (difusividad vertical minima m2/s, 1e-6),
                 SST (oisst = T del borde e inicial con la SST diaria de NOAA OISST, scripts/descargar_sst.sh; si no, 28 C)
      Mac:   bash runs/real_<CASO>/correr.sh
      CECI:  ver runs/real_<CASO>/correr_slurm.sh
Requiere numpy, scipy y, con MAREA=fes/eot20, pyTMD (correcciones nodales; pip install pyTMD), y datos/batimetria/superficies/*.nc (07) + datos/malla/hgrid.{gr3,ll} (09).
"""
import os, re, sys
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts" / "batimetria"))
from utm import utm, utm_inv                              # noqa: E402
import importlib
conj = importlib.import_module("08_batimetria_conjunto")
from scipy.interpolate import RegularGridInterpolator     # noqa: E402

CASO = os.environ.get("CASO", "prueba")
RUN = Path(os.environ["RUNDIR"]) if "RUNDIR" in os.environ else RAIZ / "runs" / f"real_{CASO}"
NCOR = int(os.environ.get("NCOR", 1))
NWS = int(os.environ.get("NWS", 2))
CARTA, ALFA, SEMILLA = os.environ.get("CARTA", "1887"), float(os.environ.get("ALFA", 0)), int(os.environ.get("SEMILLA", -1))
DATUM, VFAC, VROT, MFAC = (float(os.environ.get(k, d)) for k, d in (("DATUM", 0), ("VFAC", 1), ("VROT", 0), ("MFAC", 1)))
SALIDA_H = float(os.environ.get("SALIDA_H", 1))
SCHISM = Path(os.environ.get("SCHISM_DIR", Path.home() / "modelos" / "schism"))
BIN_MAC = SCHISM / "build" / "bin" / "pschism_AGE_BLD_STANDALONE_SH_MEM_COMM_TVD-VL"
SFLUX = RAIZ / "datos" / "forzamiento" / "sflux"
SFLUX_AIR = RAIZ / os.environ.get("SFLUX_AIR", "datos/forzamiento/sflux")   # 17-nov (V3 X2): carpeta de los sflux_air (viento climatologico); por defecto, la de siempre
SST_CSV = RAIZ / os.environ.get("SST_CSV", "datos/forzamiento/sst/oisst_habana.csv")   # 17-nov (V3 X4): OISST de otros anos
TERMICO = int(os.environ.get("TERMICO", 0))   # 17-nov (V3 X1/X2): guarda temperatura (y salinidad), terminos de flujo de calor y esfuerzo del viento
MALLA = RAIZ / "datos" / "malla"
SUP = RAIZ / "datos" / "batimetria" / "superficies"

RNDAY = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
DT = 100.0
INICIO = (int(os.environ.get("ANIO", 2016)), int(os.environ.get("MES0", 1)), 1)   # 17-nov (V3 X4): ANIO = otro ano de ERA5; 22-nov (docs/protocolo_2002.md): MES0 = mes de inicio (1 por defecto, sin cambios)
M2_AMP = 0.15                 # m, solo con MAREA=m2 (prueba)
MODELOS_MAREA = {"fes": RAIZ / "datos" / "marea" / "fes2022_habana.json", "eot20": RAIZ / "datos" / "marea" / "eot20_habana.json"}
MAREA = os.environ.get("MAREA", next((m for m, f in MODELOS_MAREA.items() if f.exists()), "m2"))
FES = MODELOS_MAREA.get(MAREA)                   # archivo de armonicos del modelo elegido (mismo formato para los dos)
RIOS, QFAC = int(os.environ.get("RIOS", 0)), float(os.environ.get("QFAC", 1))
QFAC_RIOS, QFAC_DREN = float(os.environ.get("QFAC_RIOS", 1)), float(os.environ.get("QFAC_DREN", 1))   # 26-dic (protocolo_numerica2002.md, N4): factores separados de rios y drenes, ademas de QFAC; la escorrentia no se escala
SHAPIRO0 = os.environ.get("SHAPIRO0")           # 26-dic (N3): fuerza del filtro Shapiro de la velocidad (SCHISM: 0 a 0,5; por defecto 0,5)
FRONTERA = os.environ.get("FRONTERA", "")       # 26-dic: "relaja" = relajacion de la velocidad hacia 0 junto al borde abierto (inu_uv = 1, uv_nudge.gr3)
RELAJA = 1.e-3                                  # 1/s en el borde, lineal hasta 0 a R_ESQ
DRENAJES = int(os.environ.get("DRENAJES", 0))   # 22-nov (docs/protocolo_2002.md): 1 = anade los drenajes S4-S6 de la tabla 4.8 de JICA vol. V (los que caen en Atares)
LLUVIA = int(os.environ.get("LLUVIA", 0))       # 22-nov: 1 = anade a cada fuente la escorrentia C*I*A con la lluvia horaria de ERA5 (sflux_prc)
CALOR, TURB = int(os.environ.get("CALOR", 0)), os.environ.get("TURB", "KL")
DIFFMIN = float(os.environ.get("DIFFMIN", 1e-6))
DIFFMAX = float(os.environ.get("DIFFMAX", 1e-2))   # 7-dic (protocolo_turbulencia2002.md): techo de viscosidad y difusividad del cierre GLS
ITUR, DFV0, DFH0 = os.environ.get("ITUR", "3"), os.environ.get("DFV0"), os.environ.get("DFH0")   # ITUR 0: viscosidad DFV0 y difusividad DFH0 constantes, sin cierre ni limites
SST = os.environ.get("SST", "")
ITR_MET, H_TVD = os.environ.get("ITR_MET", "3"), os.environ.get("H_TVD")   # 3-dic (protocolo_mezcla2002.md): 4 = WENO horizontal; H_TVD = profundidad minima para TVD/WENO (SCHISM 5 m; por debajo, upwind)
EPS_TVD = os.environ.get("EPS_TVD")   # tolerancia del TVD vertical implicito (eps1_tvd_imp; SCHISM 1.e-4). Comprobacion del 12-nov: 1.e-9
TRAZ = int(os.environ.get("TRAZADORES", 0))   # 1: un trazador pasivo por rio (modulo GEN; protocolo_trazadores_rios.md); pide SCHISM con USE_GEN y RIOS=1
                                              # 2: ademas un cuarto trazador que entra con 1 por los tres rios a la vez (comprobacion del control de la suma, 10-nov)
# Caudales medios (m3/s) de JICA 2004, Informe final vol. IV, tabla 1.1 (datos CIMAB, ago-2002; no hay aforos permanentes):
# Luyano 114 860, Martin Perez 62 105, Tadeo 8 004 m3/d. https://openjicareport.jica.go.jp/pdf/11767225.pdf
Q_RIOS = {"luyano": 114860 / 86400, "martin perez": 62105 / 86400, "tadeo": 8004 / 86400}
# 22-nov: drenajes de la tabla 4.8 (JICA vol. V, M4-13) que caen en Atares (zona 5) con la georreferencia de resultados/jica_estaciones.txt (aceptada solo con A2):
# nombre: (E, N UTM17N, caudal m3/s, cuenca km2 de la tabla 2.1 de JICA vol. I (San Nicolas: la de Habana Vieja, cota superior), C)
DRENES = {"san nicolas": (360883, 2557746, 0.099, 2.6, 0.5), "arroyo matadero": (360906, 2557654, 0.900, 6.8, 0.6), "agua dulce": (360978, 2557257, 0.500, 6.5, 0.5)}
# C del metodo racional de JICA vol. V, cap. 6 (M4-12/M6): 0,6 en la cuenca del dren Matadero y 0,5 en las demas; cuencas de la tabla 2.1 (Luyano 30,0; Martin Perez 13,1; Tadeo 2,6 km2)
AREA_C = {"luyano": (30.0, 0.5), "martin perez": (13.1, 0.5), "tadeo": (2.6, 0.5), **{n: (v[3], v[4]) for n, v in DRENES.items()}}
NGEN = len(Q_RIOS) + (1 if TRAZ == 2 else 0) if TRAZ else 0      # trazadores GEN: uno por rio (+ el de la suma con TRAZADORES=2)
OSM_RIOS = RAIZ / "datos" / "batimetria" / "fuentes" / "osm_rios_habana.json"
FREC = dict(m2=1.405189e-4, s2=1.454441e-4, n2=1.378797e-4, k2=1.458423e-4, k1=7.292117e-5, o1=6.759774e-5,
            p1=7.251056e-5, q1=6.495854e-5, m4=2.810378e-4, ms4=2.859630e-4, mn4=2.783986e-4)   # rad/s
H_TOPE = 200.0                # m: profundidad maxima del modelo (el talud llega a 1200 m; solo importa la onda de marea)
NV = int(os.environ.get("NIVELES", 16))                       # niveles verticales: S puros; con h_s > fondo maximo SCHISM no pide niveles Z (h_s = H_TOPE+10)
VEL3D = int(os.environ.get("VEL3D", 0))   # 18-nov (fase II de protocolo_salinidad_superficie.md): 1 guarda velocidad 3D (iof_hydro(26)) y cotas verticales (iof_hydro(25))
LEVSRC = os.environ.get("LEVSRC", "")   # 18-nov: nivel de inyeccion de T y S de los rios (lev_tr_source): "" = defecto de SCHISM (-9, fondo), "sup" = capa superior (NV), "col" = toda la columna (0)
D_ADV = 800.0                 # m: sin adveccion de momento a menos de esto del borde abierto
CD = float(os.environ.get("CD", 0.0025))
# Correccion del borde abierto (prueba del 13-oct: chorro espurio de hasta 2 m/s donde el arco abierto
# corta la costa en el extremo E, alimentado por el viento con el nivel impuesto en el borde):
ESPONJA = int(os.environ.get("ESPONJA", 1))   # friccion 0,0025 -> 0,05 a menos de R_ESQ del borde abierto
R_ESQ = 1000.0
VIENTO_BORDE = (1000.0, 2000.0)               # m: sin viento a < 1 km del borde abierto, completo a > 2 km (windfactor.gr3)


def lee_hgrid(ruta):
    L = Path(ruta).read_text().split("\n")
    ne, nn = map(int, L[1].split())
    xy = np.array([list(map(float, l.split()[1:3])) for l in L[2:2 + nn]])
    tri = np.array([list(map(int, l.split()[2:5])) for l in L[2 + nn:2 + nn + ne]]) - 1
    resto = L[2 + nn + ne:]
    return xy, tri, resto


def escribir_gr3(ruta, x, y, val, tri, cabecera="gr3", resto=None):
    with open(ruta, "w") as f:
        f.write(f"{cabecera}\n{len(tri)} {len(x)}\n")
        f.writelines(f"{k+1} {x[k]:.8f} {y[k]:.8f} {val[k]:.6g}\n" for k in range(len(x)))
        f.writelines(f"{k+1} 3 {t[0]+1} {t[1]+1} {t[2]+1}\n" for k, t in enumerate(tri))
        if resto: f.write("\n".join(resto))


def armonicos_fes(lon, lat):
    """Amplitud (m) y fase (grados, Greenwich) de cada constituyente de FES2022 en (lon, lat): bilineal en
    complejo (sin saltos de fase); si un vecino es tierra/NaN, el punto valido mas cercano."""
    out = {}
    for c, d in __import__("json").loads(FES.read_text()).items():
        A = np.array(d["amp_m"]); A[A <= 0] = np.nan                      # FES marca tierra con amplitud 0
        z = A * np.exp(-1j * np.radians(np.array(d["fase_grados"])))
        glo, gla = np.array(d["lon"]), np.array(d["lat"])
        orden = np.argsort(gla); gla, z = gla[orden], z[orden]
        f = RegularGridInterpolator((gla, glo), z, bounds_error=False, fill_value=np.nan)
        v = f(np.c_[lat, lon])
        ok = np.isfinite(z); GA, GO = np.meshgrid(gla, glo, indexing="ij")
        for k in np.where(~np.isfinite(v))[0]:
            v[k] = z[ok][np.argmin(np.hypot(GA[ok] - lat[k], GO[ok] - lon[k]))]
        out[c] = (np.abs(v), np.degrees(-np.angle(v)) % 360)
    return out


def nodales(constituyentes, dias):
    """(f, V0+u en grados) para bctides.in: V0 al inicio, f y u a mitad de la simulacion (pyTMD, convencion FES)."""
    try:
        try: from pyTMD.constituents import arguments          # pyTMD >= 3 (el modulo arguments se renombro)
        except ImportError: from pyTMD.arguments import arguments
    except ImportError:
        sys.exit("MAREA=fes/eot20 necesita pyTMD:  pip install pyTMD")
    mjd0 = (np.datetime64(f"{INICIO[0]:04d}-{INICIO[1]:02d}-{INICIO[2]:02d}") - np.datetime64("1858-11-17")).astype(int)
    _, _, G = arguments(np.array([float(mjd0)]), constituyentes, corrections="FES")
    pu, pf, _ = arguments(np.array([mjd0 + dias / 2]), constituyentes, corrections="FES")
    return pf[0], (G[0] + np.degrees(pu[0])) % 360


def desembocaduras(xy, tri, bahia_nodo):
    """Elemento de la malla en la desembocadura de cada rio de Q_RIOS (OSM): el vertice del rio mas cercano a un
    elemento de la bahia, y ese elemento. Devuelve [(nombre, elemento 0-based, distancia m)]."""
    import json, unicodedata
    plano = lambda t: unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    vias = json.loads(OSM_RIOS.read_text())["elements"]
    eb = np.where(bahia_nodo[tri].all(1))[0]; c = xy[tri[eb]].mean(1)
    out = []
    for nom in Q_RIOS:
        pts = [(g["lon"], g["lat"]) for v in vias if nom in plano(v.get("tags", {}).get("name", "")) for g in v.get("geometry", [])]
        if not pts: sys.exit(f"no encuentro el rio '{nom}' en {OSM_RIOS}")
        E, N = utm(*np.array(pts).T); d = np.hypot(E[:, None] - c[None, :, 0], N[:, None] - c[None, :, 1])
        i, j = np.unravel_index(np.argmin(d), d.shape); out.append((nom, int(eb[j]), float(d[i, j])))
    return out


def drenes(xy, tri, bahia_nodo, usados):
    """Elemento de la bahia mas cercano (centroide) a cada punto de DRENES, sin repetir elementos ni los ya usados por los rios. [(nombre, elemento 0-based, distancia m)]"""
    eb = np.where(bahia_nodo[tri].all(1))[0]; c = xy[tri[eb]].mean(1); out = []; usados = set(usados)
    for nom, (E, N, *_) in DRENES.items():
        d = np.hypot(c[:, 0] - E, c[:, 1] - N)
        for j in np.argsort(d):
            if int(eb[j]) not in usados: break
        usados.add(int(eb[j])); out.append((nom, int(eb[j]), float(d[j])))
    return out


def lluvia_horaria(lon0, lat0, rnday):
    """Intensidad de lluvia ERA5 (mm/h) en (lon0, lat0) (interpolacion bilineal de sflux_prc) en marcas horarias t = 0, 3600, ... (rnday + 1) d desde el inicio de la corrida."""
    y0, m0, d0 = INICIO; t0 = np.datetime64(f"{y0:04d}-{m0:02d}-{d0:02d}"); tt, pp = [], []
    for k in range(int(np.ceil(rnday / 28)) + 2):
        yy, mm = y0 + (m0 - 1 + k) // 12, (m0 - 1 + k) % 12 + 1
        f = SFLUX / f"sflux_prc_{yy}{mm:02d}.nc"
        if not f.exists(): continue
        from netCDF4 import Dataset
        with Dataset(f) as nc:
            lat, lon = np.asarray(nc["lat"][:, 0], float), np.asarray(nc["lon"][0, :], float); pr = np.asarray(nc["prate"][:], float)   # (t, lat, lon), kg/m2/s = mm/s
            i, j = np.searchsorted(lat, lat0) - 1, np.searchsorted(lon, lon0) - 1; a, b = (lat0 - lat[i]) / (lat[i + 1] - lat[i]), (lon0 - lon[j]) / (lon[j + 1] - lon[j])
            assert 0 <= a <= 1 and 0 <= b <= 1, (lon0, lat0)
            p = (1 - a) * ((1 - b) * pr[:, i, j] + b * pr[:, i, j + 1]) + a * ((1 - b) * pr[:, i + 1, j] + b * pr[:, i + 1, j + 1])
            base = (np.datetime64(f"{yy:04d}-{mm:02d}-01") - t0).astype(int) * 86400.0
            tt += list(base + np.asarray(nc["time"][:], float) * 86400.0); pp += list(p * 3600.0)
    assert tt and tt[0] <= 1800 and tt[-1] >= (rnday + 1) * 86400 - 3600, "faltan meses de sflux_prc para la lluvia"
    th = np.arange(0, (rnday + 1) * 86400 + 1, 3600.0)
    return th, np.clip(np.interp(th, tt, pp), 0, None)


def main():
    RUN.mkdir(parents=True, exist_ok=True); (RUN / "outputs").mkdir(exist_ok=True)
    xy, tri, resto = lee_hgrid(MALLA / "hgrid.gr3")
    x, y = xy.T; n, ne = len(x), len(tri)
    lon, lat = utm_inv(x, y)
    abierto = [int(l) - 1 for l in resto[3:3 + int(resto[2].split()[0])]]
    # batimetria del miembro en los nodos
    gx, gy, h, _ = conj.miembro(str(SUP), carta=CARTA, alfa=ALFA, sigma=conj.SIGMA if SEMILLA >= 0 else 0, semilla=max(SEMILLA, 0), datum=DATUM)
    f = RegularGridInterpolator((gy, gx), np.nan_to_num(h, nan=conj.PROF_MIN), bounds_error=False, fill_value=conj.PROF_MIN)
    prof = np.clip(f(np.c_[y, x]), conj.PROF_MIN, H_TOPE)
    escribir_gr3(RUN / "hgrid.gr3", x, y, prof, tri, f"Bahia de La Habana UTM17N carta={CARTA} alfa={ALFA} semilla={SEMILLA} datum={DATUM}", resto)
    escribir_gr3(RUN / "hgrid.ll", lon, lat, prof, tri, "hgrid.ll", resto)
    d_borde = np.min(np.hypot(x[:, None] - x[abierto][None], y[:, None] - y[abierto][None]), axis=1)
    cd = CD + (0.05 - CD) * np.clip(1 - d_borde / R_ESQ, 0, 1) ** 2 if ESPONJA else np.full(n, CD)   # todo el borde: 4,45 m/s en el arco (17-oct)
    escribir_gr3(RUN / "drag.gr3", x, y, cd, tri, "drag.gr3 (esponja junto al borde abierto)")
    assert FRONTERA in ("", "relaja"), FRONTERA
    if FRONTERA: escribir_gr3(RUN / "uv_nudge.gr3", x, y, RELAJA * np.clip(1 - d_borde / R_ESQ, 0, 1), tri, "uv_nudge (1/s): relajacion de la velocidad a 0 junto al borde abierto")
    fv = VFAC * (np.clip((d_borde - VIENTO_BORDE[0]) / (VIENTO_BORDE[1] - VIENTO_BORDE[0]), 0, 1) if ESPONJA else np.ones(n))
    if CALOR:   # flujo de calor: albedo del agua 0,06 y Jerlov tipo 7 (agua costera turbia)
        escribir_gr3(RUN / "albedo.gr3", x, y, np.full(n, 0.06), tri, "albedo.gr3")
        escribir_gr3(RUN / "watertype.gr3", x, y, np.full(n, 7.0), tri, "watertype.gr3 (Jerlov 7)")
    escribir_gr3(RUN / "windfactor.gr3", x, y, fv, tri, "windfactor: 0 junto al borde abierto")
    for nombre, v in (("diffmin.gr3", DIFFMIN), ("diffmax.gr3", DIFFMAX)):
        escribir_gr3(RUN / nombre, x, y, np.full(n, v), tri, nombre)
    # convergencia de meridianos UTM (grados) para girar el viento de geografico a la malla
    conv = np.degrees(np.arctan(np.tan(np.radians(lon + 81)) * np.sin(np.radians(lat))))
    escribir_gr3(RUN / "windrot_geo2proj.gr3", x, y, conv + VROT, tri, "windrot: convergencia UTM 17N (grados)")
    escribir_gr3(RUN / "adv.gr3", x, y, (d_borde >= D_ADV).astype(float), tri, "adv: 0 junto al borde abierto")
    import importlib as il
    malla = il.import_module("09_malla")
    mar = (~malla.en_bahia(xy)).astype(float)                # agua nueva = la que esta fuera de la bahia
    escribir_gr3(RUN / "AGE_hvar_1.ic", x, y, mar, tri, "AGE 1: 1 fuera de la bahia")
    escribir_gr3(RUN / "AGE_hvar_2.ic", x, y, np.zeros(n), tri, "AGE 2")
    if TRAZ:                                                 # trazadores de los rios: concentracion inicial 0 (flag_ic(3) = 1 en param.nml)
        assert RIOS, "TRAZADORES=1 necesita RIOS=1"
        for k in range(NGEN): escribir_gr3(RUN / f"GEN_hvar_{k + 1}.ic", x, y, np.zeros(n), tri, f"GEN {k + 1}: " + (f"trazador del rio {k + 1}" if k < len(Q_RIOS) else "suma de los tres rios"))
    (RUN / "tvd.prop").write_text("".join(f"{k+1} 1\n" for k in range(ne)))
    (RUN / "vgrid.in").write_text(
        f"2 !ivcor\n{NV} 1 {H_TOPE + 10:.1f} !nvrt, kz, h_s\nZ levels\n1 -{H_TOPE + 10:.1f}\nS levels\n5. 0. 1.e-4 !h_c, theta_b, theta_f\n"
        + "".join(f"{k+1} {-1 + k / (NV - 1):.4f}\n" for k in range(NV)))
    T0 = 28.0
    TS, TS_BORDE = ("2 2", "28.\n1.\n36.\n1.\n") if RIOS else ("0 0", "")   # T, S constantes (28 C, 36) en el borde
    if RIOS and SST == "oisst":   # T del borde = SST diaria OISST (TEM_1.th, uniforme en el borde); T inicial = la del dia 0
        import csv as _csv
        filas = list(_csv.DictReader(open(SST_CSV)))
        t0 = np.datetime64(f"{INICIO[0]:04d}-{INICIO[1]:02d}-{INICIO[2]:02d}")
        serie = [((np.datetime64(f["fecha"]) - t0).astype(int), float(f["sst_C"])) for f in filas]
        serie = [(d, v) for d, v in serie if 0 <= d <= RNDAY + 1]
        assert len(serie) >= RNDAY + 1 and serie[0][0] == 0 and [d for d, _ in serie] == list(range(len(serie))), "faltan o sobran dias de SST (SCHISM interpola TEM_1.th con paso fijo de 86400 s): python scripts/descargar_sst.sh"
        T0 = serie[0][1]
        (RUN / "TEM_1.th").write_text("".join(f"{d * 86400.0:.1f} {v:.3f}\n" for d, v in serie))
        TS, TS_BORDE = "1 2", "1.\n36.\n1.\n"
        print(f"SST OISST en el borde: {min(v for _, v in serie):.2f}-{max(v for _, v in serie):.2f} C, inicial {T0:.2f} C")
    (RUN / "ts.ic").write_text(f"2\n1 -{H_TOPE + 10:.0f}. {T0:.2f} 36.\n2 0. {T0:.2f} 36.\n")
    if RIOS:
        rio = desembocaduras(xy, tri, malla.en_bahia(xy))
        if DRENAJES:
            assert not TRAZ, "DRENAJES y TRAZADORES no se combinan"
            rio += drenes(xy, tri, malla.en_bahia(xy), [e for _, e, _ in rio])
        QB = {**{n: q * QFAC_RIOS for n, q in Q_RIOS.items()}, **{n: v[2] * QFAC_DREN for n, v in DRENES.items()}}
        for nom, e, d in rio: print(f"{'rio' if nom in Q_RIOS else 'dren'} {nom}: elemento {e + 1}, {QB[nom] * QFAC:.3f} m3/s, a {d:.0f} m " + ("del cauce OSM" if nom in Q_RIOS else "de la posicion georreferenciada"))
        (RUN / "source_sink.in").write_text(f"{len(rio)} !fuentes\n" + "".join(f"{e + 1}\n" for _, e, _ in rio) + "\n0 !sumideros\n")
        q = " ".join(f"{QB[nom] * QFAC:.4f}" for nom, _, _ in rio)
        if LLUVIA:   # Q_i(t) = Q_i * QFAC + C_i * I(t) * A_i / 3,6 (m3/s; I en mm/h, A en km2); filas horarias (paso uniforme, como TEM_1.th), sin retardo ni perdidas
            th, I = lluvia_horaria(float(lon.mean()), float(lat.mean()), RNDAY)
            filas_q = [f"{t:.0f}. " + " ".join(f"{QB[nom] * QFAC + AREA_C[nom][1] * AREA_C[nom][0] * i / 3.6:.4f}" for nom, _, _ in rio) for t, i in zip(th, I)]
            (RUN / "vsource.th").write_text("\n".join(filas_q) + "\n")
            print(f"LLUVIA: ERA5 {I[:int(RNDAY * 24)].sum():.0f} mm en {RNDAY:g} d; caudal total medio {np.mean([sum(float(v) for v in f.split()[1:]) for f in filas_q[:int(RNDAY * 24)]]):.2f} m3/s (sin lluvia {sum(QB[nom] * QFAC for nom, _, _ in rio):.2f})")
        else:
            (RUN / "vsource.th").write_text(f"0. {q}\n{RNDAY * 86400 + 86400:.0f}. {q}\n")
        # T ambiente, S = 0, AGE: agua de rio = agua nueva (C = 1, alfa = 0 -> edad 0 al entrar)
        # Columnas de msource.th = indice global de trazador (T, S, GEN_1..GEN_n, AGE_1, AGE_2), cada uno con una columna por fuente
        # (schism_step.F90: read(65,*) ath3(1:nsources, 1:ntracers)). GEN_k vale 1 en la fuente k y 0 en las demas (protocolo de trazadores).
        gen = [" ".join("1." if i == k else "0." for i in range(len(rio))) for k in range(len(rio))] if TRAZ else []
        if TRAZ == 2: gen.append(" ".join("1." for _ in rio))                # GEN_4: 1 en las tres fuentes
        m = " ".join(["-9999."] * len(rio) + ["0."] * len(rio) + gen + ["1."] * len(rio) + ["0."] * len(rio))
        (RUN / "msource.th").write_text(f"0. {m}\n{RNDAY * 86400 + 86400:.0f}. {m}\n")
    GENF = " 2" if TRAZ else ""                      # bctides.in: una bandera por modulo de trazadores (T, S, [GEN], AGE); GEN tipo 2 = valor fijo 0 en el borde
    if TRAZ: TS_BORDE += "0. " * NGEN + "\n1.\n"      # GEN: valores en el borde y factor de relajacion
    if MAREA in MODELOS_MAREA:
        arm = armonicos_fes(lon[abierto], lat[abierto]); cs = list(arm)
        ff, eq = nodales(cs, RNDAY)
        b = [f"{INICIO} marea {MAREA} ({len(cs)} constituyentes)", "0 40. !ntip, tip_dp", f"{len(cs)} !nbfr"]
        b += [f"{c.upper()}\n{FREC[c]:.6e} {ff[k]:.5f} {eq[k]:.3f}" for k, c in enumerate(cs)]
        b += ["1 !nope", f"{len(abierto)} 3 0 {TS}{GENF} 0 !nodos, elev=armonica, vel, T, S, [GEN], AGE"]
        for c in cs:
            b += [c.upper()] + [f"{a * MFAC:.5f} {g:.2f}" for a, g in zip(*arm[c])]
        (RUN / "bctides.in").write_text("\n".join(b) + "\n" + TS_BORDE)
        print(f"marea {MAREA} en el borde: " + ", ".join(f"{c.upper()} {arm[c][0].mean() * 100:.1f} cm" for c in cs))
    else:
        (RUN / "bctides.in").write_text(
            f"{INICIO} marea M2 de prueba uniforme\n0 40. !ntip, tip_dp\n1 !nbfr\nM2\n1.405189e-04 1.0 0.0\n"
            f"1 !nope\n{len(abierto)} 3 0 {TS}{GENF} 0 !nodos, elev=armonica, vel, T, S, [GEN], AGE\nM2\n"
            + "".join(f"{M2_AMP * MFAC} 0.\n" for _ in abierto) + TS_BORDE)
    s = RUN / "sflux"; s.mkdir(exist_ok=True)
    for q in s.glob("*.nc"): q.unlink()
    y0, m0, _ = INICIO; nmes = int(np.ceil(RNDAY / 28)) + 1
    fin = __import__("datetime").date(y0, m0, 1) + __import__("datetime").timedelta(days=int(np.ceil(RNDAY)))
    kmin = (fin.year - y0) * 12 + fin.month - m0 + 1   # meses hasta el dia final; los de mas solo se enlazan si existen
    for k in range(nmes):
        yy, mm = y0 + (m0 - 1 + k) // 12, (m0 - 1 + k) % 12 + 1
        if k >= kmin and not (SFLUX_AIR / f"sflux_air_{yy}{mm:02d}.nc").exists(): break
        for tipo in ("air", "rad", "prc"):
            fuente = (SFLUX_AIR if tipo == "air" else SFLUX) / f"sflux_{tipo}_{yy}{mm:02d}.nc"
            assert fuente.exists(), f"falta {fuente}: ejecuta antes scripts/era5_a_sflux.py"
            (s / f"sflux_{tipo}_1.{k+1}.nc").symlink_to(os.path.relpath(fuente, s))
    (s / "sflux_inputs.txt").write_text(
        "&sflux_inputs\nair_1_max_window_hours=745.,\nrad_1_max_window_hours=745.,\nprc_1_max_window_hours=745.,\n/\n")
    p = (SCHISM / "sample_inputs" / "param.nml").read_text()
    cambios = {"CORE": dict(ipre=0, ibc=0 if RIOS else 1, ibtp=1, rnday=RNDAY, dt=DT, ntracer_age=2, **({"ntracer_gen": NGEN} if TRAZ else {}),
                            nspool=int(SALIDA_H * 3600 / DT), ihfskip=int(86400 / DT)),
               "OPT": dict(start_year=INICIO[0], start_month=INICIO[1], start_day=INICIO[2],
                           start_hour=0, utc_start=0, if_source=RIOS, dramp_ss=2, ics=1, ihot=0, ncor=NCOR, coricoef=0,
                           slam0=round(float(lon.mean()), 4), sfea0=round(float(lat.mean()), 4),
                           nchi=0, ic_elev=0, nadv=0, nws=NWS, wtiminc=DT, ishapiro=1, drampwind=1, iwindoff=ESPONJA,
                           ihconsv=CALOR, itur=int(ITUR), **({"dfv0": DFV0, "dfh0": DFH0} if ITUR == "0" else {}), mid=f"'{TURB}'", itr_met=int(ITR_MET), **({"h_tvd": H_TVD} if H_TVD else {}), **({"shapiro0": SHAPIRO0} if SHAPIRO0 else {}), **({"inu_uv": 1} if FRONTERA else {}), level_age=-999, **({"lev_tr_source(1)": {"sup": NV, "col": 0}[LEVSRC], "lev_tr_source(2)": {"sup": NV, "col": 0}[LEVSRC]} if LEVSRC else {}), **({"eps1_tvd_imp": EPS_TVD} if EPS_TVD else {}), **{"flag_ic(1)": 2, "flag_ic(2)": 2}),
               "SCHOUT": {"nhot": 0, "iout_sta": 0, "iof_hydro(1)": 1, "iof_hydro(14)": 1,
                          "iof_hydro(16)": 1, "iof_hydro(19)": RIOS, "iof_hydro(25)": VEL3D, "iof_hydro(26)": VEL3D, "iof_age(1)": 1,
                          **{f"iof_gen({k + 1})": 1 for k in range(NGEN)},
                          **({f"iof_hydro({k})": 1 for k in (5, 6, 7, 8, 9, 10, 15, 18)} if TERMICO else {})}}   # 5-10 flujos, 15 esfuerzo del viento, 18 temperatura (indices del param.nml de SCHISM)   # AGE_1 = edad en dias (alfa/C/86400)
    for sec, kv in cambios.items():
        a = p.index(f"&{sec}"); b = p.index("\n/", a); bloque = p[a:b]
        for k, v in kv.items():
            patron = re.compile(rf"^(\s*){re.escape(k)}\s*=.*$", re.M)
            if len(patron.findall(bloque)) == 1:
                bloque = patron.sub(lambda mt: f"{mt.group(1)}{k} = {v}", bloque)
            else:
                bloque += f"\n  {k} = {v}"
        p = p[:a] + bloque + p[b:]
    (RUN / "param.nml").write_text(p)
    pasos = int(round(RNDAY * 86400 / DT))
    (RUN / "correr.sh").write_text(f"""#!/usr/bin/env bash
# Mac: 1 proceso de calculo + 2 scribes. Uso: bash {os.path.relpath(RUN, RAIZ)}/correr.sh
set -eo pipefail
cd "$(dirname "$0")"
source "$HOME/miniforge3/etc/profile.d/conda.sh"; conda activate bahia
NP=${{NP:-3}}; NS=2
START=$(date +%s)
mpirun -np $NP {BIN_MAC} $NS > outputs/pantalla.log 2>&1 || true
grep -q "Run completed successfully" outputs/mirror.out || {{ echo "!! SCHISM fallo: mira outputs/pantalla.log y outputs/fatal.error"; exit 1; }}
T=$(( $(date +%s) - START ))
echo "tiempo: $T s para {pasos} pasos con $((NP-NS)) proceso(s) de calculo" | tee outputs/tiempo.txt
""")
    (RUN / "correr_slurm.sh").write_text(f"""#!/bin/bash
# CECI (NIC5 o Lemaitre4). Desde el Mac:
#   rsync -aL {os.path.relpath(RUN, RAIZ)}/ nic5:real_{CASO}/      (-L copia los sflux enlazados)
#   ssh nic5 'cd real_{CASO} && for n in 4 8 16 32; do sbatch --ntasks=$((n+2)) correr_slurm.sh; done'
#SBATCH --job-name=bahia_{CASO}
#SBATCH --time=02:00:00
#SBATCH --mem-per-cpu=2000
#SBATCH --output=slurm_%j.out
set -eo pipefail
module purge >/dev/null 2>&1 || true
# los mismos modulos con los que se compilo SCHISM en cada cluster (cluster/schism_<cluster>.log)
case "$SLURM_CLUSTER_NAME" in
  nic5) module load releases/2023b foss/2023b netCDF-Fortran/4.6.1-gompi-2023b ;;
  *)    module load releases/2024a foss/2024a netCDF-Fortran/4.6.1-gompi-2024a ;;
esac
module list 2>&1 | tail -5
NS=2
D=n${{SLURM_NTASKS}}_$SLURM_JOB_ID; mkdir -p $D/outputs
cp -rL $(ls | grep -v -e '^n[0-9]' -e '^slurm_') $D/ 2>/dev/null || true
cd $D
START=$(date +%s)
srun $HOME/schism/build/bin/pschism_AGE_BLD_STANDALONE_SH_MEM_COMM_TVD-VL $NS > outputs/pantalla.log 2>&1 || true
T=$(( $(date +%s) - START ))
grep -q "Run completed successfully" outputs/mirror.out && OK=si || OK=no
echo "$SLURM_CLUSTER_NAME ntasks=$SLURM_NTASKS calculo=$((SLURM_NTASKS-NS)) pasos={pasos} segundos=$T completo=$OK" | tee -a ../coste.txt
""")
    print(f"{n} nodos, {ne} elementos, {len(abierto)} nodos de borde abierto; prof {prof.min():.1f}-{prof.max():.0f} m; "
          f"bahia {int((mar == 0).sum())} nodos; {RNDAY:g} dias ({pasos} pasos); NCOR={NCOR}; listo en {RUN}")


if __name__ == "__main__":
    main()
