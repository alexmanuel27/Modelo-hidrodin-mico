#!/usr/bin/env bash
# X2 (3-dic): salinidad del mar frente a la bocana, sep-dic de 2002, de GLORYS12V1 (Copernicus Marine, GLOBAL_MULTIYEAR_PHY_001_030,
# dataset cmems_mod_glo_phy_my_0.083deg_P1D-m, variable so; cuenta gratuita). JICA 2004 no tiene estacion exterior en 2002 (solo
# P. del Chivo y Caleta de San Lazaro en jun y nov de 2001, tabla 4.11). Caja: 23,16-23,34 N, 82,50-82,20 O (celdas de mar de 1/12 grado
# delante de la bocana; las de tierra salen enmascaradas), 0-20 m. Registra la descarga en datos/forzamiento/glorys/descargas.tsv
# y escribe resultados/glorys_2002.txt. Uso, en el Mac con red y el entorno bahia:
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
python3 - "$D/$F" <<'P'
import sys, numpy as np, netCDF4 as nc
z = nc.Dataset(sys.argv[1]); s = np.ma.filled(z["so"][:].astype(float), np.nan)          # (t, prof, lat, lon)
T = nc.num2date(z["time"][:], z["time"].units, only_use_cftime_datetimes=False)
dep = z["depth"][:]; mar = np.isfinite(s[0, 0]); L = []
L += [f"GLORYS12V1 (cmems_mod_glo_phy_my_0.083deg_P1D-m), salinidad frente a la bocana; {int(mar.sum())} celdas de mar de {mar.size}; niveles {', '.join(f'{d:.1f}' for d in dep)} m"]
def media(m, k=0): return float(np.nanmean(s[np.array(m)][:, k][:, mar]))
for nom, m in (("sep", [x.month == 9 for x in T]), ("oct", [x.month == 10 for x in T]), ("nov", [x.month == 11 for x in T]), ("dic", [x.month == 12 for x in T]),
               ("10-20 dic (ventana principal)", [x.month == 12 and 10 <= x.day <= 20 for x in T])):
    sup = media(m); L += [f"  {nom}: superficie ({dep[0]:.1f} m) {sup:.2f}; " + ", ".join(f"{dep[k]:.0f} m {media(m, k):.2f}" for k in range(1, len(dep))) + f"; (36 - S_sup) / 4,12 = {(36 - sup) / 4.12:+.2f} del hueco"]
L += ["  min / max diario en superficie, sep-dic: %.2f / %.2f" % (np.nanmin(np.nanmean(s[:, 0][:, mar], axis=1)), np.nanmax(np.nanmean(s[:, 0][:, mar], axis=1)))]
L += ["  Fraccion del hueco: estimacion de primer orden (la bahia es sobre todo agua de mar, asi que S11 baja casi lo mismo que el borde); no es una corrida."]
t = "\n".join(L); print(t); open("resultados/glorys_2002.txt", "w").write(t + "\n")
P
