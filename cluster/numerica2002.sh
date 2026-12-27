#!/usr/bin/env bash
# N1-N5 y frontera (docs/protocolo_numerica2002.md). Desde el Mac, con acceso a lemaitre4:
#   bash cluster/numerica2002.sh lanzar     sube los casos y lanza los trabajadores (5 + 4)
#   bash cluster/numerica2002.sh recoger    estado, baja los resumenes y extracciones, y lee el resultado
#   bash cluster/numerica2002.sh lanzar16 | recoger16     los 16 pares con la frontera relajada (docs/protocolo_frontera16.md)
#   bash cluster/numerica2002.sh n5 N1      genera, sube y lanza N5 = N4 + el ajuste dado (N1, N1b, N2, N3 o N3b)
set -euo pipefail
cd "$(dirname "$0")/.."
remoto() { ssh -n lemaitre4 "bash -lc '$1'"; }      # sin comillas simples dentro de $1
sube() { rsync -aR "$@" ./datos/forzamiento/sflux ./datos/conjunto/posproceso_malla.npz ./datos/observaciones/jica2004_estaciones_utm.csv ./datos/malla/hgrid.gr3 \
           ./scripts/posproceso.py ./scripts/jica_extrae_estaciones.py lemaitre4:bahia/; }
slurm() { remoto "squeue -u \$USER" || { echo "!! Slurm no responde: no se lanza nada"; exit 1; }; }
case "${1:-}" in
lanzar)
  slurm; remoto "ls -d bahia/runs/numerica2002/trabajadores bahia/runs/frontera2016/trabajadores 2>/dev/null" && { echo "!! ya se lanzo antes: usa recoger"; exit 1; }
  remoto "df -h ~ | tail -1; du -sh bahia/runs/dos2002/m0002"
  sube ./runs/numerica2002 ./runs/frontera2016
  remoto "cd bahia/runs/numerica2002 && bash lanzar_trabajadores.sh 5 && cd ../frontera2016 && bash lanzar_trabajadores.sh 4 && squeue -u \$USER" ;;
recoger)
  remoto "squeue -u \$USER; cd bahia/runs; for d in numerica2002/m* frontera2016/m*; do echo \"\$d dias=\$(ls \$d/outputs/out2d_*.nc 2>/dev/null | wc -l) \$(ls \$d | grep -E \"^(HECHO|FALLOS|NO_)\" | xargs) \$(cat \$d/NO_EVALUABLE 2>/dev/null)\"; done" || true
  for r in numerica2002 frontera2016; do
    rsync -a --include='*/' --include='jica_2002_*.npz' --include='resumen.*' --include='coste.txt' --include='NO_EVALUABLE' --include='extraccion.log' --exclude='*' "lemaitre4:bahia/runs/$r/" "runs/$r/"; done
  python scripts/numerica2002.py ;;
n5)
  : "${2:?falta el ajuste: N1, N1b, N2, N3 o N3b}"; slurm
  CONJ_N5=$2 CONJ_DIR=runs/numerica2002 CONJ_DIAS=122 CONJ_SEG=10 CONJ_ESCRIBAS=6 CONJ_HORAS=12 CONJ_MARGEN=4 CONJ_GUARDAR=0,1,2,3,4,5,7 python scripts/conjunto.py numerica2002_n5
  sube ./runs/numerica2002/m0004 ./runs/numerica2002/correr_array.sh
  remoto "cd bahia/runs/numerica2002 && bash lanzar_trabajadores.sh 5 && squeue -u \$USER" ;;
lanzar16)
  slurm; remoto "ls -d bahia/runs/frontera16/trabajadores 2>/dev/null" && { echo "!! ya se lanzo antes: usa recoger16"; exit 1; }
  sube ./runs/frontera16
  remoto "cd bahia/runs/frontera16 && bash lanzar_trabajadores.sh 32 && squeue -u \$USER | tail -n +2 | wc -l | xargs echo trabajos en la cola:" ;;
recoger16)
  remoto "squeue -u \$USER -h -o %T | sort | uniq -c; cd bahia/runs/frontera16; echo hechas: \$(ls m*/HECHO 2>/dev/null | wc -l) de 32; ls m*/FALLOS 2>/dev/null | xargs echo con fallos:" || true
  rsync -a --include='*/' --include='resumen.*' --include='coste.txt' --exclude='*' lemaitre4:bahia/runs/frontera16/ runs/frontera16/
  python scripts/frontera16.py ;;
*) sed -n 2,6p "$0"; exit 1 ;;
esac
