#!/usr/bin/env bash
# Arma el repo publico (datos + configuracion + resultados + codigo) en build/publicacion/ (fuera de git).
# Solo copia lo que se puede redistribuir (lista explicita abajo; ver publicacion/DATA_SOURCES.md).
# Uso: bash scripts/preparar_publicacion.sh [destino]     -> luego: cd destino && git init && git add . && git commit ...
#      ZENODO=1 bash scripts/preparar_publicacion.sh     -> ademas build/zenodo/: resumenes de los 704 + 64 con calor (~2 GB, no van a GitHub)
# Opcion B (28-nov): repo nuevo SIN historial; el historial de cada protocolo va exportado en docs/historial/ (git log -p),
# con los hashes y fechas del repo de trabajo. En el articulo se citan fechas y protocolos, no hashes verificables.
set -euo pipefail
cd "$(dirname "$0")/.."
DEST=${1:-build/publicacion}
INCLUIR=(
  scripts/*.py scripts/*.sh scripts/batimetria/*.py scripts/batimetria/*.sh
  cluster/compilar_schism_ceci.sh cluster/compilar_combine_hotstart.sh cluster/inventario.sh cluster/termico_2023.sh cluster/extraer_termico_2023.sh
  datos/batimetria/fuentes/descargas.tsv datos/batimetria/fuentes/osm_costa_habana.json datos/batimetria/fuentes/osm_rios_habana.json
  datos/batimetria/fuentes/gebco_habana.nc datos/batimetria/fuentes/gebco_habana_tid.nc
  datos/batimetria/fuentes/carta_1889_harvard_fgdc.xml datos/batimetria/fuentes/carta_1898_leventhal_manifest.json
  datos/batimetria/sondeos datos/batimetria/superficies/volumenes_conjunto.json
  datos/batimetria/superficies/batimetria_{1879,1887}.nc datos/batimetria/superficies/diferencia_1887_1879.nc
  datos/mapa/ne_50m_admin_0_countries.geojson datos/mapa/descargas.tsv
  datos/malla datos/conjunto/diseno.csv datos/conjunto/posproceso_malla.npz
  datos/marea/eot20_habana.json datos/marea/descargas.tsv
  datos/forzamiento/sflux datos/forzamiento/sst
  datos/forzamiento/glorys/glorys_bocana_2002.nc datos/forzamiento/glorys/descargas.tsv
  datos/landsat/escenas.csv datos/landsat/escenas_interior.csv datos/landsat/termico_2023 datos/landsat/stqa_2023
  datos/sentinel2/rejilla.npz datos/sentinel2/README.md datos/sentinel2/escenas.csv datos/sentinel2/focos.csv
  datos/observaciones/lopez_perez_2013.csv
  docs/protocolo_*.md docs/resultados_robustez.md docs/procedencia_datos.md
  resultados docs/figuras
)
# resumenes pequenos (con las extracciones en estaciones de JICA, que son salida del modelo); los del conjunto van a Zenodo
PEQ=(mecanismo robustez robustez_largo base_eps borde28 trazadores salinidad termico anios dos2002 inversa2002 mezcla2002 turbulencia2002)
GRANDES=(conjunto conjunto_calor)
if [ -e "$DEST" ]; then echo "Elige un destino nuevo para conservar la version anterior: $DEST"; exit 1; fi
mkdir -p "$DEST"
for p in "${INCLUIR[@]}"; do [ -e "$p" ] || { echo "!! falta $p"; exit 1; }; done
rsync -aR --exclude '__pycache__' --exclude '.DS_Store' "${INCLUIR[@]}" "$DEST/"
for d in "${PEQ[@]}"; do for f in runs/$d/m[0-9][0-9][0-9][0-9]/resumen.json; do
  [ -e "$f" ] || continue; m=$(dirname "$f"); o="$DEST/resultados/$d/$(basename "$m")"; mkdir -p "$o"
  cp "$m"/resumen.json "$m"/resumen.npz "$o/"; for x in "$m"/jica_*.npz; do [ -e "$x" ] && cp "$x" "$o/"; done
done; done
cp runs/termico/m0000/termico_diario.csv "$DEST/resultados/termico/m0000/"
for m in dos2002/m0002 inversa2002/m000{0,1,2}; do
  cp "runs/$m/vsource.th" "$DEST/resultados/$m/"
done
cp runs/robustez/m0000/{hgrid.gr3,source_sink.in} "$DEST/resultados/robustez/m0000/"
python3 scripts/caso_termico_2023.py "$DEST/caso_2023"
cmp "$DEST/caso_2023/inputs.sha256" runs/termico_2023_v5/inputs.sha256
for f in model_2023.npz snapshot_2023.nc; do test -s "$DEST/resultados/termico_2023/$f"; done
python3 scripts/reproducir_v5.py --export "$DEST"
# historial de cada protocolo (lo que el articulo cita con fecha)
mkdir -p "$DEST/docs/historial"
for f in docs/protocolo_*.md docs/resultados_robustez.md; do   # resultados_robustez.md guarda la lectura de robustez_largo (14-nov)
  if [[ "$f" == docs/protocolo_termico_2023.md || "$f" == docs/protocolo_stqa_2023.md ]] && ! git ls-files --error-unmatch "$f" >/dev/null 2>&1; then
    # The revision check was documented locally. Do not invent a commit or a preregistration.
    shasum -a 256 "$f" > "$DEST/docs/historial/$(basename "$f" .md).sha256"
    continue
  fi
  git log --follow -p --date=iso-strict --format='commit %H%nDate:   %ad%n%n    %s%n' -- "$f" > "$DEST/docs/historial/$(basename "$f" .md).log"
  [ -s "$DEST/docs/historial/$(basename "$f" .md).log" ] || { echo "!! historial vacio: $f"; exit 1; }
done
cp publicacion/README.md publicacion/DATA_SOURCES.md publicacion/LICENSE publicacion/LICENSE-DATA.md publicacion/CITATION.cff publicacion/.zenodo.json "$DEST/"
printf '__pycache__/\n.DS_Store\nruns/\nbuild/\ndatos/forzamiento/era5/\ndatos/forzamiento/fes2022/\ndatos/forzamiento/eot20/\ndatos/marea/fes2022_habana.json\n*.tif\n*.jpg\n' > "$DEST/.gitignore"
# nada que no se pueda redistribuir: informe JICA (PDF, paginas, tablas transcritas), practicos, FES2022, escaneos de cartas
if find "$DEST" \( -name '*practicos*' -o -name 'jica_2004_*' -o -name 'jica2004_*' -o -name 'fes2022_habana.json' -o -name '*.tif' -o -name '*.jpg' \) | grep -q .; then
  echo "!! archivo no redistribuible en $DEST"; exit 1; fi
(cd "$DEST" && find . -type f ! -path './SHA256SUMS' ! -path './.git/*' -print0 | sort -z | xargs -0 shasum -a 256 > SHA256SUMS)
echo "listo: $DEST ($(du -sh "$DEST" | cut -f1), $(find "$DEST" -type f | wc -l | tr -d ' ') archivos)"
if [ "${ZENODO:-0}" = 1 ]; then   # resumenes grandes, aparte (Zenodo, con DOI propio)
  Z=build/zenodo; rm -rf "$Z"; mkdir -p "$Z"
  for d in "${GRANDES[@]}"; do
    ls runs/$d/m[0-9][0-9][0-9][0-9]/resumen.json >/dev/null || { echo "!! faltan resumenes de $d"; exit 1; }
    tar -cf "$Z/resumenes_$d.tar" runs/$d/m[0-9][0-9][0-9][0-9]/resumen.json runs/$d/m[0-9][0-9][0-9][0-9]/resumen.npz
  done
  { printf 'archivo\tbytes\tsha256\n'; for d in "${GRANDES[@]}"; do for f in runs/$d/m[0-9][0-9][0-9][0-9]/resumen.{json,npz}; do
      printf '%s\t%s\t%s\n' "$f" "$(wc -c < "$f" | tr -d ' ')" "$(shasum -a 256 "$f" | cut -d' ' -f1)"; done; done; } > "$Z/MANIFEST.tsv"
  cp datos/conjunto/diseno.csv publicacion/zenodo/README.md publicacion/zenodo/metadata.json "$Z/"
  (cd "$Z" && shasum -a 256 resumenes_*.tar diseno.csv MANIFEST.tsv README.md > SHA256SUMS)
  echo "zenodo: $Z ($(du -sh "$Z" | cut -f1))"
fi
