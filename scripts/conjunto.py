#!/usr/bin/env python3
"""Conjunto de Saltelli: diseno, generacion de los casos SCHISM y lanzador para Lemaitre4.

  python scripts/conjunto.py diseno  [N=64]      -> datos/conjunto/diseno.csv (versionado)
  CONJ_DIR=runs/mecanismo CONJ_DIAS=365 python scripts/conjunto.py mecanismo   -> 3 experimentos de mecanismo
  CONJ_DIR=runs/robustez CONJ_DIAS=120 CONJ_SEG=20 python scripts/conjunto.py robustez -> 5 pruebas de la densidad
  CONJ_DIR=runs/robustez_largo CONJ_DIAS=365 CONJ_SEG=10 CONJ_HORAS=12 CONJ_MARGEN=3 python scripts/conjunto.py robustez_largo -> m0000, m0001, m0005 a 365 d
  CONJ_DIR=runs/trazadores CONJ_DIAS=120 CONJ_SEG=10 CONJ_ESCRIBAS=6 CONJ_POSPROCESO=0 CONJ_BIN=... python scripts/conjunto.py trazadores -> 4 casos
  python scripts/conjunto.py prueba               -> autoprueba: Jansen sobre Ishigami con la misma construccion
  python scripts/conjunto.py generar [J=6] [m,m,...]  -> runs/conjunto/mNNNN/ (caso_real.py por miembro, J a la vez;
                                                    solo los miembros indicados si se da la lista)
                                                    + runs/conjunto/correr_array.sh
Diseno: Saltelli (2002) con Sobol aleatorizado (scipy.stats.qmc): matrices A, B y AB_i -> N*(d+2) miembros;
los indices de Sobol (Jansen) salen de las mismas corridas. Todos los miembros: marea EOT20 y rios de JICA 2004
(2,14 m3/s) x qfac, con densidad. 120 dias por miembro, metricas en los ultimos 30 (26-oct: con densidad la edad se
estabiliza en ~30 d; margen para caudales bajos). Parametros (rangos acordados el 16-oct-2026; qfac el 26-oct):"""
import csv, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.stats import qmc

RAIZ = Path(__file__).resolve().parent.parent
DISENO = RAIZ / "datos" / "conjunto" / "diseno.csv"
RUNS = RAIZ / os.environ.get("CONJ_DIR", "runs/conjunto")     # p. ej. CONJ_DIR=runs/largo CONJ_DIAS=365
DIAS, SALIDA_H, NUCLEOS = int(os.environ.get("CONJ_DIAS", 120)), 4, 4
SEG = min(DIAS, int(os.environ.get("CONJ_SEG", 20)))   # dias por tramo de Slurm (hotstart entre tramos)
H_POR_DIA = 0.35   # limite de Slurm por dia simulado: 2x el peor medido en el conjunto (60 d en 9,0 h, 1-nov); 324 tramos de 60 d murieron por tiempo
ESCRIBAS = int(os.environ.get("CONJ_ESCRIBAS", 3))   # trazadores: 6 (3 mas por GEN_1..3) # SCHISM exige >= 1 scribe por variable 3D de salida (AGE_1 + salinidad + ...)
BIN = os.environ.get("CONJ_BIN", "$HOME/schism/build/bin/pschism_AGE_BLD_STANDALONE_SH_MEM_COMM_TVD-VL")   # trazadores: el de build_gen
POSPROCESO = int(os.environ.get("CONJ_POSPROCESO", 1))   # 0: sin posproceso ni borrado de campos (trazadores)
GUARDAR = tuple(int(x) for x in os.environ.get("CONJ_GUARDAR", "0,1,2").split(","))   # CONJ_GUARDAR=0,1,2,3 para runs/salinidad (18-nov: m0003 tambien necesita los campos)                           # miembros que conservan los campos completos (figuras); el resto solo resumen.*
SEMILLA_DISENO = 20261016

# nombre, transformacion u in [0,1) -> valor
PARAM = [
    ("carta",   lambda u: "1879" if u < 0.5 else "1887"),             # dos levantamientos del s. XIX
    ("alfa",    lambda u: u),                                          # estado de dragado 0-1
    ("semilla", lambda u: int(u * 1_000_000)),                         # realizacion del error de carta (sigma 0,9 m, L 150 m)
    ("datum",   lambda u: 0.5 * u),                                    # nivel de referencia de la carta, 0 a +0,5 m
    ("cd",      lambda u: float(np.exp(np.log(0.001) + u * np.log(5)))),  # friccion de fondo 0,001-0,005, log-uniforme
    ("vfac",    lambda u: 0.8 + 0.4 * u),                              # fuerza del viento x0,8-1,2
    ("vrot",    lambda u: -15 + 30 * u),                               # direccion del viento +-15 grados
    ("mfac",    lambda u: 0.9 + 0.2 * u),                              # amplitud de la marea x0,9-1,1
    ("qfac",    lambda u: float(np.exp(np.log(0.25) + u * np.log(8)))),   # caudal de los rios x0,25-2 (JICA 2004), log-uniforme
]
__doc__ += "\n" + "\n".join(f"  {n}" for n, _ in PARAM)


def diseno(N):
    d = len(PARAM)
    U = qmc.Sobol(2 * d, scramble=True, seed=SEMILLA_DISENO).random(N)   # N potencia de 2
    A, B = U[:, :d], U[:, d:]
    filas = [("A", j, A[j]) for j in range(N)] + [("B", j, B[j]) for j in range(N)]
    for i in range(d):
        ABi = A.copy(); ABi[:, i] = B[:, i]
        filas += [(f"AB{i + 1}", j, ABi[j]) for j in range(N)]
    DISENO.parent.mkdir(parents=True, exist_ok=True)
    with open(DISENO, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["miembro", "bloque", "j"] + [n for n, _ in PARAM] + [f"u_{n}" for n, _ in PARAM])
        for m, (bl, j, u) in enumerate(filas):
            w.writerow([m, bl, j] + [t(v) for (_, t), v in zip(PARAM, u)] + [f"{v:.6f}" for v in u])
    print(f"{len(filas)} miembros = {N} x ({d} + 2) -> {DISENO}")
    return filas


def prueba():
    """Mismas matrices A, B, AB_i y estimadores de Jansen sobre Ishigami (indices exactos conocidos)."""
    d, N = 3, 4096; U = qmc.Sobol(2 * d, scramble=True, seed=1).random(N); A, B = U[:, :d], U[:, d:]
    f = lambda u: (lambda x: np.sin(x[:, 0]) + 7 * np.sin(x[:, 1]) ** 2 + 0.1 * x[:, 2] ** 4 * np.sin(x[:, 0]))(np.pi * (2 * u - 1))
    fA, fB = f(A), f(B); V = np.var(np.r_[fA, fB])
    for i, (s_ex, st_ex) in enumerate([(0.314, 0.558), (0.442, 0.442), (0.0, 0.244)]):
        ABi = A.copy(); ABi[:, i] = B[:, i]; fAB = f(ABi)
        S, ST = (V - 0.5 * np.mean((fB - fAB) ** 2)) / V, 0.5 * np.mean((fA - fAB) ** 2) / V
        assert abs(S - s_ex) < 0.02 and abs(ST - st_ex) < 0.02, (i, S, ST)
    print("autoprueba Saltelli/Jansen: ok")


def lee():
    with open(DISENO) as f: return list(csv.DictReader(f))


def uno(fila):
    m = int(fila["miembro"]); run = RUNS / f"m{m:04d}"
    if (run / "param.nml").exists(): return m, "ya"
    env = {**os.environ, "RUNDIR": str(run), "CASO": f"c{m:04d}", "CARTA": fila["carta"], "ALFA": fila["alfa"],
           "SEMILLA": fila["semilla"], "DATUM": fila["datum"], "CD": fila["cd"], "VFAC": fila["vfac"],
           "VROT": fila["vrot"], "MFAC": fila["mfac"], "QFAC": fila["qfac"], "SALIDA_H": str(SALIDA_H),
           "MAREA": "eot20", "RIOS": "1", **fila.get("extra", {})}   # conjunto: EOT20 (CC BY) + rios JICA y densidad (21-oct, Alex)
    r = subprocess.run([sys.executable, str(RAIZ / "scripts" / "caso_real.py"), str(DIAS)], env=env, capture_output=True, text=True)
    if r.returncode: (run.parent / f"error_m{m:04d}.txt").write_text(r.stdout + r.stderr); return m, "ERROR"
    for q in ("correr.sh", "correr_slurm.sh"): (run / q).unlink(missing_ok=True)
    return m, "ok"


# Experimentos de mecanismo: un miembro central, marea EOT20; se anade un proceso cada vez
BASE = dict(carta="1887", alfa="0.5", semilla="-1", datum="0.25", cd="0.0025", vfac="1", vrot="0", mfac="1", qfac="1")
MECANISMO = [("solo marea", {"NWS": "0", "RIOS": "0"}), ("marea + viento", {"NWS": "2", "RIOS": "0"}),
             ("marea + viento + rios y densidad", {"NWS": "2", "RIOS": "1"})]
# Robustez de la circulacion por densidad (26-oct): miembro central con rios; se cambia una cosa cada vez.
# shortcut: sin evaporacion/precipitacion (pide recompilar SCHISM con PREC_EVAP); E - P neta ~0,1 m3/s, ~5 % de los rios.
ROBUSTEZ = [("base (rios JICA, densidad por salinidad)", {}), ("+ flujo de calor ERA5", {"CALOR": "1"}),
            ("cierre k-epsilon", {"TURB": "KE"}), ("32 niveles verticales", {"NIVELES": "32"}),
            ("difusividad minima x10 (1e-5)", {"DIFFMIN": "1e-5"}),
            ("+ flujo de calor con SST OISST en borde e inicio", {"CALOR": "1", "SST": "oisst"})]   # 5-nov: borde a 28 C fijo era sospechoso

# Trazadores por rio (8-nov, docs/protocolo_trazadores_rios.md): 4 casos con GEN_1..3; SCHISM compilado con USE_GEN (build_gen).
TRAZADORES = [("T0 caudal x1 (referencia)", {}), ("T1 caudal x0,25", {"QFAC": "0.25"}), ("T2 caudal x2", {"QFAC": "2"}),
              ("T3 flujo de calor con SST OISST", {"CALOR": "1", "SST": "oisst"})]


TRABAJADOR = r"""#!/bin/bash -l
#SBATCH --ntasks=@NTASKS@
#SBATCH --nodes=1
#SBATCH --time=@HORAS@:00:00
#SBATCH --mem-per-cpu=4000
#SBATCH --output=trabajadores/%x_%j.out
# Avanza los miembros de su carril (m % NCARRILES == CARRIL) tramo a tramo con correr_array.sh, hasta que no quepa
# otro tramo en el tiempo que le queda. Lo lanza lanzar_trabajadores.sh. Un miembro que falla 4 veces se aparta
# (fichero FALLOS) para no repetir sin fin.
cd "$SLURM_SUBMIT_DIR"; mkdir -p trabajadores
FIN_TRABAJO=$(( $(date +%s) + @HORAS@ * 3600 - 300 ))
PEND=""
for d in m[0-9]*; do
  i=$((10#${d#m}))
  [ $((i % NCARRILES)) -eq "$CARRIL" ] && [ ! -f "$d/HECHO" ] && [ "$(cat "$d/FALLOS" 2>/dev/null || echo 0)" -lt 4 ] && PEND="$PEND $d"
done
[ -z "$PEND" ] && { echo "carril $CARRIL: nada pendiente"; exit 0; }
sbatch --job-name="$SLURM_JOB_NAME" --dependency=afterany:"$SLURM_JOB_ID" --export=ALL,CARRIL="$CARRIL",NCARRILES="$NCARRILES" trabajador.sh
for d in $PEND; do
  while [ ! -f "$d/HECHO" ]; do
    [ $(( FIN_TRABAJO - $(date +%s) )) -lt $(( @MARGEN@ * 3600 )) ] && { echo "sin tiempo para otro tramo"; exit 0; }
    if ! SLURM_ARRAY_TASK_ID=$((10#${d#m})) bash correr_array.sh; then
      echo $(( $(cat "$d/FALLOS" 2>/dev/null || echo 0) + 1 )) > "$d/FALLOS"; break
    fi
  done
done
"""


def caso_dt():
    import re
    return re.search(r"^DT = ([0-9.]+)", (RAIZ / "scripts" / "caso_real.py").read_text(), re.M).group(1)


def generar(J, solo=None, filas=None):
    filas = filas or [f for f in lee() if solo is None or int(f["miembro"]) in solo]; RUNS.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(J) as ex:
        for k, (m, est) in enumerate(ex.map(uno, filas)):
            if est == "ERROR" or k % 50 == 0: print(f"m{m:04d}: {est}  ({k + 1}/{len(filas)})", flush=True)
    n = len(filas)
    K = int(np.ceil(DIAS / SEG)); conc = int(os.environ.get("CONJ_SIMULTANEOS", 25))   # por array (tramo); con 2-3 tramos activos a la vez son ~50-75: mas de ~60 no aumenta el ritmo y alarga cada tramo (diag 2-nov)
    (RUNS / "correr_array.sh").write_text(f"""#!/bin/bash -l
# Lemaitre4. Un tramo de {SEG} d por trabajo; lanzar.sh encadena los {K} tramos (cada miembro sigue a su propio tramo
# anterior con --dependency=aftercorr). Desde la raiz del repo en el Mac:
#   rsync -aR ./{RUNS.relative_to(RAIZ)} ./datos/forzamiento/sflux ./scripts/posproceso.py ./datos/conjunto/posproceso_malla.npz lemaitre4:bahia/
#   ssh lemaitre4 'bash -lc "cd bahia/{RUNS.relative_to(RAIZ)} && bash lanzar.sh"'        (prueba: bash lanzar.sh 0-1)
#SBATCH --job-name=bahia_conj
#SBATCH --ntasks={NUCLEOS + ESCRIBAS}
#SBATCH --nodes=1
#SBATCH --time={int(np.ceil(SEG * H_POR_DIA)) + 1:02d}:00:00
#SBATCH --mem-per-cpu=4000
#SBATCH --output=slurm_%A_%a.out
set -eo pipefail
module purge >/dev/null 2>&1 || true
case "$SLURM_CLUSTER_NAME" in
  nic5) module load releases/2023b foss/2023b netCDF-Fortran/4.6.1-gompi-2023b ;;
  *)    module load releases/2024a foss/2024a netCDF-Fortran/4.6.1-gompi-2024a ;;
esac
cd $(printf "m%04d" $SLURM_ARRAY_TASK_ID)
[ -f HECHO ] && {{ echo "ya hecho"; exit 0; }}
LIMITE=""; [ -f antes.sh ] && source antes.sh   # 26-dic: condiciones propias del miembro (numerica2002)
DT={caso_dt()}; TOTAL={DIAS}; SEG={SEG}; PASOS_SEG=$(( SEG * 86400 / ${{DT%.*}} ))
# reanudar: combinar el hotstart por rango que dejo el tramo anterior (outputs/hotstart_000000_<paso>.nc)
IT=$(ls outputs/hotstart_000000_*.nc 2>/dev/null | sed 's/.*_\\([0-9]*\\)\\.nc/\\1/' | sort -n | tail -1 || true)
if [ -n "$IT" ]; then
  (cd outputs && $HOME/schism/build/bin/combine_hotstart7 -i $IT > combine.log 2>&1) && mv "outputs/hotstart_it=$IT.nc" hotstart.nc
  IHOT=2; HECHOS=$(( IT * ${{DT%.*}} / 86400 ))
else
  IHOT=0; HECHOS=0
fi
FIN=$(( HECHOS + SEG < TOTAL ? HECHOS + SEG : TOTAL ))
sed -i -E "s/^( *rnday *=).*/\\1 $FIN/; s/^( *ihot *=).*/\\1 $IHOT/; s/^( *nhot *=).*/\\1 1/; s/^( *nhot_write *=).*/\\1 $PASOS_SEG/" param.nml
echo "tramo: dias $HECHOS -> $FIN de $TOTAL (ihot=$IHOT)"
mv outputs/mirror.out outputs/mirror_hasta_$HECHOS.out 2>/dev/null || true   # el "Run completed" debe ser de este tramo
START=$(date +%s)
$LIMITE srun {BIN} {ESCRIBAS} > outputs/pantalla_$FIN.log 2>&1 || true
grep -q "Run completed successfully" outputs/mirror.out && OK=si || OK=no
T=$(( $(date +%s) - START ))
echo "$SLURM_ARRAY_TASK_ID $SLURM_CLUSTER_NAME tramo=$HECHOS-$FIN segundos=$T completo=$OK" >> ../coste.txt
[ $OK = si ] || exit 1                                   # corta la cadena de este miembro
# el hotstart por rango del tramo anterior se borra solo ahora: si el tramo muere a medias, el siguiente intento lo
# vuelve a combinar (shortcut: un tramo muerto mientras escribe su propio hotstart dejaria uno parcial; no visto)
[ -n "$IT" ] && find outputs -maxdepth 1 -name "hotstart_0*_${{IT}}.nc" -delete
[ $FIN -lt $TOTAL ] && exit 0                            # quedan tramos
# ultimo tramo: posproceso (numpy + netCDF4) y, si salio bien, borrar los campos completos
P=no
if [ {POSPROCESO} = 1 ]; then
module load netcdf4-python/1.7.1.post2-foss-2024a >/dev/null 2>&1 || true
python ../../../scripts/posproceso.py . ../../../datos/conjunto/posproceso_malla.npz > posproceso.log 2>&1 && P=si
[ $P = si ] && [ -f despues.sh ] && source despues.sh
case " {' '.join(map(str, GUARDAR))} " in *" $SLURM_ARRAY_TASK_ID "*) ;; *) [ $P = si ] && rm -f outputs/*.nc ;; esac
else P=omitido; fi
echo "$SLURM_ARRAY_TASK_ID posproceso=$P" >> ../coste.txt; touch HECHO
""")
    (RUNS / "lanzar.sh").write_text(f"""#!/bin/bash -l
# Encadena los {K} tramos de {SEG} d. Uso: bash lanzar.sh [rango del array, por defecto 0-{n - 1}]
R=${{1:-0-{n - 1}}}
J=$(sbatch --parsable --array=$R%{conc} correr_array.sh); echo "tramo 1: $J"
for k in $(seq 2 {K}); do
  J=$(sbatch --parsable --array=$R%{conc} --dependency=aftercorr:$J --kill-on-invalid-dep=yes correr_array.sh); echo "tramo $k: $J"
done
""")
    # Trabajadores (3-nov): con cientos de miembros, la cadena de arrays con aftercorr se atasca (Slurm separa las tareas
    # en orden de indice y una tarea cuya dependencia no se cumple bloquea a las demas). En su lugar, CARRILES trabajos
    # fijos: cada uno avanza sus miembros (m % CARRILES == carril) tramo a tramo y deja en cola a su sucesor
    # (afterany: sigue aunque este muera por tiempo). Maximo CARRILES miembros a la vez; un corte no arrastra a nadie.
    (RUNS / "trabajador.sh").write_text(TRABAJADOR.replace("@NTASKS@", str(NUCLEOS + ESCRIBAS)).replace("@HORAS@", os.environ.get("CONJ_HORAS", str(int(np.ceil(SEG * H_POR_DIA)) + 1)))
                                         .replace("@MARGEN@", os.environ.get("CONJ_MARGEN", str(int(np.ceil(SEG * 0.2))))))   # CONJ_HORAS / CONJ_MARGEN: horas del trabajador y margen para otro tramo   # empieza otro tramo si quedan >= 4 h (20 d: 1,5-3 h con <= 50 a la vez)
    (RUNS / "lanzar_trabajadores.sh").write_text("""#!/bin/bash -l
# Uso: bash lanzar_trabajadores.sh [carriles, por defecto 50]
N=${1:-50}
mkdir -p trabajadores
for c in $(seq 0 $((N - 1))); do
  sbatch --parsable --job-name=bahia_t$c --export=ALL,CARRIL=$c,NCARRILES=$N trabajador.sh
done | wc -l | xargs echo trabajadores lanzados:
""")
    print(f"listo: {n} casos en {RUNS}; lanzador {RUNS / 'correr_array.sh'}")


if __name__ == "__main__":
    accion = sys.argv[1] if len(sys.argv) > 1 else "diseno"
    if accion == "diseno":
        filas = diseno(int(sys.argv[2]) if len(sys.argv) > 2 else 64)
    elif accion == "prueba":
        prueba()
    elif accion == "mecanismo":     # CONJ_DIR=runs/mecanismo CONJ_DIAS=365 python scripts/conjunto.py mecanismo
        filas = [dict(BASE, miembro=str(k), extra={"MAREA": "eot20", **e}) for k, (_, e) in enumerate(MECANISMO)]
        for k, (nom, _) in enumerate(MECANISMO): print(f"m{k:04d}: {nom}")
        generar(3, filas=filas)
    elif accion == "robustez":      # CONJ_DIR=runs/robustez CONJ_DIAS=120 CONJ_SEG=20 python scripts/conjunto.py robustez
        filas = [dict(BASE, miembro=str(k), extra=e) for k, (_, e) in enumerate(ROBUSTEZ)]
        for k, (nom, _) in enumerate(ROBUSTEZ): print(f"m{k:04d}: {nom}")
        generar(6, filas=filas)
    elif accion == "robustez_largo":   # 14-nov (revision, A1): base, m0001 (calor, borde 28 C) y m0005 (calor + OISST) de robustez hasta todo 2016. CONJ_DIR=runs/robustez_largo CONJ_DIAS=365 CONJ_SEG=10 CONJ_HORAS=12 CONJ_MARGEN=3
        filas = [dict(BASE, miembro=str(k), extra={"MAREA": "eot20", **ROBUSTEZ[k][1]}) for k in (0, 1, 5)]
        for k in (0, 1, 5): print(f"m{k:04d}: {ROBUSTEZ[k][0]}, 365 d")
        generar(3, filas=filas)
    elif accion == "calor16":   # 15-nov (revision, A1 opcional): miembros 0-15 (los 16 primeros del bloque A) con flujo de calor + SST OISST, 120 d. CONJ_DIR=runs/conjunto_calor CONJ_DIAS=120 CONJ_SEG=20 python scripts/conjunto.py calor16
        filas = [dict(f, extra={"CALOR": "1", "SST": "oisst"}) for f in lee() if int(f["miembro"]) < 16]
        print(f"{len(filas)} miembros del conjunto con CALOR=1 y SST=oisst"); generar(6, filas=filas)
    elif accion == "calor64":   # 16-nov (V2 B4): los 64 miembros del bloque A (0-63) con calor + OISST, 120 d; los 0-15 ya existen en runs/conjunto_calor (uno() los salta). CONJ_DIR=runs/conjunto_calor CONJ_DIAS=120 CONJ_SEG=20 python scripts/conjunto.py calor64; luego bash lanzar.sh 16-63
        filas = [dict(f, extra={"CALOR": "1", "SST": "oisst"}) for f in lee() if int(f["miembro"]) < 64]
        ya = sum((RUNS / f"m{int(f['miembro']):04d}" / "param.nml").exists() for f in filas)
        print(f"{len(filas)} miembros con CALOR=1 y SST=oisst ({ya} ya generados)"); generar(6, filas=filas)
    elif accion == "termico":   # 17-nov (V3 X1/X2): 365 d con T y flujos guardados. m0000 calor+OISST viento real (repite m0005 de robustez_largo con salidas), m0001 calor+OISST viento climatologico, m0002 sin calor viento climatologico. Antes: python scripts/viento_climatologico.py. CONJ_DIR=runs/termico CONJ_DIAS=365 CONJ_SEG=10 CONJ_HORAS=12 CONJ_MARGEN=3 CONJ_ESCRIBAS=4 python scripts/conjunto.py termico   (4 escribas: SCHISM abortó con 3, "Too few scribes (3) ... output variables (4)")
        clim = {"SFLUX_AIR": "datos/forzamiento/sflux_climviento"}; t = {"MAREA": "eot20", "TERMICO": "1"}
        casos = [("calor + OISST, viento real (repite m0005)", {"CALOR": "1", "SST": "oisst"}), ("calor + OISST, viento climatologico", {"CALOR": "1", "SST": "oisst", **clim}), ("sin calor, viento climatologico", clim)]
        filas = [dict(BASE, miembro=str(k), extra={**t, **e}) for k, (_, e) in enumerate(casos)]
        for k, (nom, _) in enumerate(casos): print(f"m{k:04d}: {nom}, 365 d")
        generar(3, filas=filas)
    elif accion == "anios":   # 17-nov (V3 X4): miembro central 120 d en 2017-2025, con y sin calor (+ OISST del ano). m = 2*(ano-2017) con calor, +1 sin calor. Antes: bash scripts/descargar_sst_anios.sh. CONJ_DIR=runs/anios CONJ_DIAS=120 CONJ_SEG=20 python scripts/conjunto.py anios
        filas = []
        for a in range(2017, 2026):
            filas += [dict(BASE, miembro=str(2 * (a - 2017)), extra={"MAREA": "eot20", "CALOR": "1", "SST": "oisst", "ANIO": str(a), "SST_CSV": "datos/forzamiento/sst/oisst_habana_2017_2025.csv"}),
                      dict(BASE, miembro=str(2 * (a - 2017) + 1), extra={"MAREA": "eot20", "ANIO": str(a)})]
        for f in filas: print(f"m{int(f['miembro']):04d}: {f['extra']['ANIO']} {'con' if 'CALOR' in f['extra'] else 'sin'} calor")
        generar(6, filas=filas)
    elif accion == "salinidad":   # 18-nov (fase II de docs/protocolo_salinidad_superficie.md): miembro central 120 d con velocidad 3D y cotas; m0000 control (T y S de los rios en el fondo, defecto de SCHISM), m0001 en la capa superior, m0002 en toda la columna, m0003 = m0001 con caudal x1,7005. CONJ_DIR=runs/salinidad CONJ_DIAS=120 CONJ_SEG=20 CONJ_ESCRIBAS=6 python scripts/conjunto.py salinidad
        casos = [("control: rios en el fondo (defecto), velocidad 3D", {}), ("rios en la capa superior", {"LEVSRC": "sup"}), ("rios en toda la columna", {"LEVSRC": "col"}), ("rios en la capa superior, caudal x1,7005", {"LEVSRC": "sup", "QFAC": "1.7005"})]
        filas = [dict(BASE, miembro=str(k), extra={"MAREA": "eot20", "VEL3D": "1", **e}) for k, (_, e) in enumerate(casos)]
        for k, (nom, _) in enumerate(casos): print(f"m{k:04d}: {nom}")
        generar(4, filas=filas)
    elif accion == "dos2002":   # 22-nov (docs/protocolo_2002.md): miembro central con ERA5 y OISST de 2002, 1-sep a 31-dic (122 d), calor, velocidad 3D, rios en la capa superior; m0000 caudales de la tabla 4.8 (tres rios), m0001 + drenajes S4-S6 en Atares, m0002 = m0001 + escorrentia de la lluvia de ERA5. Antes: descargar_era5.py 200209 200301, era5_a_sflux.py 200209 200301, descargar_sst_2002.sh. CONJ_DIR=runs/dos2002 CONJ_DIAS=122 CONJ_SEG=20 CONJ_ESCRIBAS=6 CONJ_HORAS=12 CONJ_MARGEN=3 python scripts/conjunto.py dos2002
        d2 = {"MAREA": "eot20", "CALOR": "1", "SST": "oisst", "ANIO": "2002", "MES0": "9", "SST_CSV": "datos/forzamiento/sst/oisst_habana_2002.csv", "VEL3D": "1", "LEVSRC": "sup"}
        casos = [("2002, caudales de la tabla 4.8 (tres rios)", {}), ("+ drenajes S4-S6 en Atares", {"DRENAJES": "1"}), ("+ drenajes y escorrentia de la lluvia de ERA5", {"DRENAJES": "1", "LLUVIA": "1"})]
        filas = [dict(BASE, miembro=str(k), extra={**d2, **e}) for k, (_, e) in enumerate(casos)]
        for k, (nom, _) in enumerate(casos): print(f"m{k:04d}: {nom}")
        generar(3, filas=filas)
    elif accion == "inversa2002":   # 26-nov (docs/protocolo_inversa2002.md): m0002 de dos2002 (rios + drenes S4-S6 + escorrentia ERA5) con QFAC 2, 4, 8 sobre rios y drenes (la escorrentia no se escala). CONJ_DIR=runs/inversa2002 y las mismas CONJ_* que dos2002
        d2 = {"MAREA": "eot20", "CALOR": "1", "SST": "oisst", "ANIO": "2002", "MES0": "9", "SST_CSV": "datos/forzamiento/sst/oisst_habana_2002.csv", "VEL3D": "1", "LEVSRC": "sup", "DRENAJES": "1", "LLUVIA": "1"}
        filas = [dict(BASE, miembro=str(k), extra={**d2, "QFAC": q}) for k, q in enumerate(("2", "4", "8"))]
        for k, q in enumerate(("2", "4", "8")): print(f"m{k:04d}: dos2002/m0002 con caudal de rios y drenes x{q}")
        generar(3, filas=filas)
    elif accion == "mezcla2002":   # 3-dic (docs/protocolo_mezcla2002.md): dos2002/m0002 con menos mezcla: (a) DIFFMIN 1e-7, (b) WENO (itr_met 4) con h_tvd 1 m, (c) = (a) con QFAC 4. CONJ_DIR=runs/mezcla2002 y las mismas CONJ_* que dos2002
        d2 = {"MAREA": "eot20", "CALOR": "1", "SST": "oisst", "ANIO": "2002", "MES0": "9", "SST_CSV": "datos/forzamiento/sst/oisst_habana_2002.csv", "VEL3D": "1", "LEVSRC": "sup", "DRENAJES": "1", "LLUVIA": "1"}
        casos = [("(a) difusividad y viscosidad minimas x0,1 (DIFFMIN 1e-7)", {"DIFFMIN": "1e-7"}), ("(b) WENO horizontal (itr_met 4), h_tvd 1 m", {"ITR_MET": "4", "H_TVD": "1."}), ("(c) = (a) con rios y drenes x4", {"DIFFMIN": "1e-7", "QFAC": "4"})]
        filas = [dict(BASE, miembro=str(k), extra={**d2, **e}) for k, (_, e) in enumerate(casos)]
        for k, (nom, _) in enumerate(casos): print(f"m{k:04d}: {nom}")
        generar(3, filas=filas)
    elif accion == "turbulencia2002":   # 7-dic (docs/protocolo_turbulencia2002.md): dos2002/m0002 con (d) techo del cierre GLS x0,1 (DIFFMAX 1e-3) y (e) sin cierre: viscosidad 1e-3 y difusividad 1e-6 constantes (itur 0). CONJ_DIR=runs/turbulencia2002 y las mismas CONJ_* que dos2002
        d2 = {"MAREA": "eot20", "CALOR": "1", "SST": "oisst", "ANIO": "2002", "MES0": "9", "SST_CSV": "datos/forzamiento/sst/oisst_habana_2002.csv", "VEL3D": "1", "LEVSRC": "sup", "DRENAJES": "1", "LLUVIA": "1"}
        casos = [("(d) techo de viscosidad y difusividad x0,1 (DIFFMAX 1e-3)", {"DIFFMAX": "1e-3"}), ("(e) sin cierre turbulento: viscosidad 1e-3, difusividad 1e-6 (itur 0)", {"ITUR": "0", "DFV0": "1.e-3", "DFH0": "1.e-6"})]
        filas = [dict(BASE, miembro=str(k), extra={**d2, **e}) for k, (_, e) in enumerate(casos)]
        for k, (nom, _) in enumerate(casos): print(f"m{k:04d}: {nom}")
        generar(2, filas=filas)
    elif accion in ("numerica2002", "numerica2002_n5"):   # 26-dic (docs/protocolo_numerica2002.md): dos2002/m0002 con N1 H_TVD, N2 32 niveles, N3 Shapiro, N4 reparto GEF-PNUD; _n5: N4 + el ajuste de CONJ_N5 (N1, N2 o N3). CONJ_DIR=runs/numerica2002 CONJ_DIAS=122 CONJ_SEG=10 CONJ_ESCRIBAS=6 CONJ_HORAS=12 CONJ_MARGEN=4 CONJ_GUARDAR=0,1,2,3,4,5,7 (5 y 7: reservas de N1 y N3; con 5 carriles van detras de m0000 y m0002)
        d2 = {"MAREA": "eot20", "CALOR": "1", "SST": "oisst", "ANIO": "2002", "MES0": "9", "SST_CSV": "datos/forzamiento/sst/oisst_habana_2002.csv", "VEL3D": "1", "LEVSRC": "sup", "DRENAJES": "1", "LLUVIA": "1"}
        aj = {"N1": {"ITR_MET": "3", "H_TVD": "1."}, "N2": {"NIVELES": "32"}, "N3": {"SHAPIRO0": "0.1"}, "N1b": {"ITR_MET": "3", "H_TVD": "2."}, "N3b": {"SHAPIRO0": "0.25"}, "N4": {"QFAC_RIOS": "0.557", "QFAC_DREN": "1.651"}}
        if accion == "numerica2002": casos = [(k, n, aj[n]) for k, n in ((0, "N1"), (1, "N2"), (2, "N3"), (3, "N4"), (5, "N1b"), (7, "N3b"))]
        else: casos = [(4, "N4 + " + os.environ["CONJ_N5"], {**aj["N4"], **aj[os.environ["CONJ_N5"]]})]
        filas = [dict(BASE, miembro=str(k), extra={**d2, **e}) for k, _, e in casos]
        for k, nom, e in casos: print(f"m{k:04d}: {nom} {e}")
        generar(4, filas=filas)
        LIM = int(5 * 213.3 * SEG)   # s por tramo: 5 veces la base (dos2002/m0002: 26 026 s de calculo en 122 d)
        for k, _, _ in casos:
            d = RUNS / f"m{k:04d}"; a = ""
            if k in (0, 5): a = f'LIMITE="timeout -k 60 {LIM}"\nT=$(sed -n "s/^{k} .*segundos=\\([0-9]*\\) completo=no/\\1/p" ../coste.txt 2>/dev/null | tail -1 || true)\n[ -n "$T" ] && {{ [ "$T" -ge {LIM} ] && echo "coste: un tramo de {SEG} d pasa de 5 veces la base ($T s)" > NO_EVALUABLE || echo "la corrida se para" > NO_EVALUABLE; exit 1; }}\n'
            if k == 2: a = '[ -f ../coste.txt ] && grep -q "^2 .*completo=no" ../coste.txt && { echo "la corrida se para" > NO_EVALUABLE; exit 1; }\n'
            if k == 5: a = '[ -f ../m0000/HECHO ] && { touch NO_HIZO_FALTA HECHO; exit 0; }\ngrep -q ^coste ../m0000/NO_EVALUABLE 2>/dev/null || { echo "espera a N1"; exit 1; }\n' + a
            if k == 7: a = '[ -f ../m0002/HECHO ] && { touch NO_HIZO_FALTA HECHO; exit 0; }\n[ -f ../m0002/NO_EVALUABLE ] || { echo "espera a N3"; exit 1; }\n'
            if a: (d / "antes.sh").write_text(a + "true\n")   # correr_array.sh va con set -e
            (d / "despues.sh").write_text("N=$(basename $PWD); (cd ../../.. && for v in '31 42 oct' '28 45 oct_s' '100 111 dic' '92 122 dic_s'; do set -- $v; python scripts/jica_extrae_estaciones.py " + str(RUNS.relative_to(RAIZ)) + "/$N $1 $2 jica_2002_$3.npz; done) > extraccion.log 2>&1 || echo \"extraccion con fallos: mira extraccion.log\"\n")
    elif accion == "frontera2016":   # 26-dic (docs/protocolo_numerica2002.md, 5): miembros 23 y 46 del bloque A, sin y con calor, con relajacion de la velocidad en el borde. CONJ_DIR=runs/frontera2016 CONJ_DIAS=120 CONJ_SEG=20 CONJ_HORAS=12 CONJ_MARGEN=3
        D = {int(f["miembro"]): f for f in lee()}; calor = {"CALOR": "1", "SST": "oisst"}
        casos = [(23, {}), (23, calor), (46, {}), (46, calor)]
        filas = [dict(D[m], miembro=str(k), extra={"FRONTERA": "relaja", **e}) for k, (m, e) in enumerate(casos)]
        for k, (m, e) in enumerate(casos): print(f"m{k:04d}: miembro {m} {'con' if e else 'sin'} calor, FRONTERA=relaja")
        generar(4, filas=filas)
    elif accion == "frontera16":   # 27-dic (docs/protocolo_frontera16.md): miembros 0-15 sin calor (m0000-m0015) y con calor (m0016-m0031), con relajacion de la velocidad en el borde. CONJ_DIR=runs/frontera16 CONJ_DIAS=120 CONJ_SEG=20 CONJ_HORAS=12 CONJ_MARGEN=3 CONJ_GUARDAR=99
        D = {int(f["miembro"]): f for f in lee()}; calor = {"CALOR": "1", "SST": "oisst"}
        filas = [dict(D[k % 16], miembro=str(k), extra={"FRONTERA": "relaja", **(calor if k > 15 else {})}) for k in range(32)]
        print("m0000-m0015: miembros 0-15 sin calor; m0016-m0031: los mismos con calor; FRONTERA=relaja"); generar(6, filas=filas)
    elif accion == "paso2_2016":   # 26-nov (docs/protocolo_inversa2002.md, paso 2; solo si la lectura de diciembre es APORTES o APORTES Y MEZCLA): miembro central 2016 sin calor, como los 704, con QFAC del entorno (CONJ_QFAC). CONJ_DIR=runs/paso2_2016 CONJ_DIAS=120 CONJ_SEG=20 CONJ_ESCRIBAS=6 CONJ_HORAS=12 CONJ_MARGEN=3 CONJ_QFAC=<Q(S11)/2,141> python scripts/conjunto.py paso2_2016
        q = os.environ["CONJ_QFAC"]; print(f"m0000: miembro central 2016, caudal x{q}, sin calor"); generar(1, filas=[dict(BASE, miembro="0", extra={"MAREA": "eot20", "QFAC": q})])
    elif accion == "deltast":   # 19-nov (protocolo_analisis_x.md, 1): repite m0001 de robustez_largo (calor, borde a 28 C, viento real) con T y flujos guardados para el diagrama dS-dT. 133 h-nucleo medidas. CONJ_DIR=runs/borde28 CONJ_DIAS=365 CONJ_SEG=10 CONJ_HORAS=12 CONJ_MARGEN=3 CONJ_ESCRIBAS=4 python scripts/conjunto.py deltast
        filas = [dict(BASE, miembro="0", extra={"MAREA": "eot20", "CALOR": "1", "TERMICO": "1"})]
        print("m0000: calor, borde a 28 C, 365 d, con T y flujos guardados"); generar(1, filas=filas)
    elif accion == "borde_prueba":   # 15-nov (revision, A9): miembro central 10 d: control, sin Coriolis, sin viento. CONJ_DIR=runs/borde_prueba CONJ_DIAS=10 CONJ_SEG=10 python scripts/conjunto.py borde_prueba
        casos = [("control (Coriolis y viento)", {}), ("sin Coriolis (NCOR=0)", {"NCOR": "0"}), ("sin viento (NWS=0)", {"NWS": "0"})]
        filas = [dict(BASE, miembro=str(k), extra={"MAREA": "eot20", **e}) for k, (_, e) in enumerate(casos)]
        for k, (nom, _) in enumerate(casos): print(f"m{k:04d}: {nom}")
        generar(3, filas=filas)
    elif accion == "trazadores":    # CONJ_DIR=runs/trazadores CONJ_DIAS=120 CONJ_SEG=10 CONJ_ESCRIBAS=6 CONJ_POSPROCESO=0 CONJ_BIN='$HOME/schism/build_gen/bin/<ejecutable>' python scripts/conjunto.py trazadores
        filas = [dict(BASE, miembro=str(k), extra={"MAREA": "eot20", "TRAZADORES": "1", **e}) for k, (_, e) in enumerate(TRAZADORES)]
        for k, (nom, _) in enumerate(TRAZADORES): print(f"m{k:04d}: {nom}")
        generar(4, filas=filas)
    elif accion == "trazador_suma":   # comprobacion del control (10-nov): T1 con un 4.o trazador que entra por los tres rios. CONJ_DIR=runs/trazador_suma CONJ_DIAS=120 CONJ_SEG=10 CONJ_ESCRIBAS=7 CONJ_POSPROCESO=0 CONJ_HORAS=8 CONJ_MARGEN=1 CONJ_BIN=... python scripts/conjunto.py trazador_suma
        print("m0000: T1 (caudal x0,25) + GEN_4 = suma de los tres rios"); generar(1, filas=[dict(BASE, miembro="0", extra={"MAREA": "eot20", "TRAZADORES": "2", "QFAC": "0.25"})])
    elif accion == "trazador_suma_eps":   # comprobacion del 12-nov: igual que trazador_suma con eps1_tvd_imp = 1e-9 (mismas CONJ_* con CONJ_DIR=runs/trazador_suma_eps)
        print("m0000: T1 + GEN_4, eps1_tvd_imp = 1.e-9"); generar(1, filas=[dict(BASE, miembro="0", extra={"MAREA": "eot20", "TRAZADORES": "2", "QFAC": "0.25", "EPS_TVD": "1.e-9"})])
    elif accion == "base_eps":   # comprobacion del 13-nov: T0 (caso central con trazadores) con eps1_tvd_imp = 1e-9. CONJ_DIR=runs/base_eps CONJ_DIAS=120 CONJ_SEG=10 CONJ_ESCRIBAS=6 CONJ_POSPROCESO=0 CONJ_HORAS=8 CONJ_MARGEN=1 CONJ_BIN=...
        print("m0000: T0 (caudal x1), eps1_tvd_imp = 1.e-9"); generar(1, filas=[dict(BASE, miembro="0", extra={"MAREA": "eot20", "TRAZADORES": "1", "EPS_TVD": "1.e-9"})])
    elif accion == "trazadores_eps":   # 13-nov: T2 y T3 con eps1_tvd_imp = 1e-9 (m0002, m0003; T0 y T1 ya estan en base_eps y trazador_suma_eps). CONJ_DIR=runs/trazadores_eps, mismas CONJ_* que base_eps
        filas = [dict(BASE, miembro=str(k), extra={"MAREA": "eot20", "TRAZADORES": "1", "EPS_TVD": "1.e-9", **TRAZADORES[k][1]}) for k in (2, 3)]
        for k in (2, 3): print(f"m{k:04d}: {TRAZADORES[k][0]}, eps1_tvd_imp = 1.e-9")
        generar(2, filas=filas)
    elif accion == "generar":
        generar(int(sys.argv[2]) if len(sys.argv) > 2 else 6,
                [int(m) for m in sys.argv[3].split(",")] if len(sys.argv) > 3 else None)
    else:
        sys.exit(__doc__)
