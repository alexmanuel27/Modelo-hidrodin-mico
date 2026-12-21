#!/usr/bin/env bash
# X2 (3-dic): salinidad del mar frente a la bocana, sep-dic de 2002, de GLORYS12V1 (Copernicus Marine, GLOBAL_MULTIYEAR_PHY_001_030,
# dataset cmems_mod_glo_phy_my_0.083deg_P1D-m, variable so; cuenta gratuita). JICA 2004 no tiene estacion exterior en 2002 (solo
# P. del Chivo y Caleta de San Lazaro en jun y nov de 2001, tabla 4.11). Caja: 23,16-23,34 N, 82,50-82,20 O (celdas de mar de 1/12 grado
# delante de la bocana; las de tierra salen enmascaradas), 0-20 m. Registra la descarga en datos/forzamiento/glorys/descargas.tsv
# y escribe resultados/glorys_2002.txt con scripts/glorys2002.py. Uso, en el Mac con red y el entorno bahia:
#   pip install copernicusmarine && copernicusmarine login      (una vez)
#   bash scripts/descargar_glorys_2002.sh
set -euo pipefail
cd "$(dirname "$0")/.."
D=datos/forzamiento/glorys; mkdir -p "$D"; F=glorys_bocana_2002.nc; DS=cmems_mod_glo_phy_my_0.083deg_P1D-m
[ -f "$D/descargas.tsv" ] || printf 'archivo\turl\tfecha_acceso_utc\tbytes\tsha256\n' > "$D/descargas.tsv"
if [ ! -s "$D/$F" ]; then
  copernicusmarine subset --dataset-id "$DS" --variable so --start-datetime 2002-09-01T00:00:00 --end-datetime 2002-12-31T00:00:00 \
    --minimum-longitude -82.50 --maximum-longitude -82.20 --minimum-latitude 23.16 --maximum-latitude 23.34 \
    --minimum-depth 0 --maximum-depth 20 --output-directory "$D" --output-filename "$F"
  printf '%s\t%s\t%s\t%s\t%s\n' "$F" "copernicusmarine subset $DS so 2002-09-01/2002-12-31 23.16-23.34N 82.50-82.20W 0-20m" "$(date -u +%Y-%m-%dT%H:%MZ)" \
    "$(wc -c < "$D/$F" | tr -d ' ')" "$(shasum -a 256 "$D/$F" | cut -d' ' -f1)" >> "$D/descargas.tsv"
fi
python3 scripts/glorys2002.py "$D/$F"      # lectura fijada en docs/protocolo_glorys2002.md
