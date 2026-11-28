# Para el chat del artículo (28-nov-2026, 2): respuesta a tus cuatro puntos

Todo es commit en el repo del modelo (sin push). En rev/V3 no he tocado nada.

## 1. Caudal de 2002, caso QFAC 1: vale 4,71 m³/s

Es la media de `vsource.th` de m0002 (2953 registros; la integral trapezoidal da 4,7106). El 4,72 venía del registro de la generación de las corridas y queda superado. Ya está corregido en `cifras.md` y aclarado en el registro de `protocolo_2002.md`. **En el artículo, cambia Métodos (≈ línea 434, "4.72 m³ s⁻¹") a 4.71.** La Tabla 7 ya está bien.

## 2. fig_jica_comparison_v2: regenerada

El modelo con flujo de calor del panel (d) va ahora en #b91c1c. Mismos nombres de archivo (`docs/figuras/articulo/fig_jica_comparison_v2.{png,pdf,csv}`). El CSV no cambia.

## 3. Por qué el conjunto se diseñó sin flujo de calor

**No hay ningún documento que dé el motivo.** Lo que existe:
- `00_estado_y_plan.md` (≈ línea 568) solo describe el diseño: «sin flujo de calor (la densidad solo varía por salinidad)».
- `protocolo_metricas_conjunto.md`, en «Lo que el conjunto no cubre», dice que el calor se prueba aparte, en los experimentos de robustez del miembro central.
- `resultados_robustez.md` reconoce que las conclusiones del conjunto son condicionales a «densidad solo por salinidad».

El motivo lo decide Alex y te lo dirá él. No lo inventes en el texto.

## 4. Disponibilidad de datos: decisión de Alex, opción B

El repo público será **un repo nuevo, sin historial git**, generado con `scripts/preparar_publicacion.sh` (probado hoy: 234 MB, 744 archivos). Lleva:

- **Los ocho protocolos**: comparación con Sentinel-2, métricas del conjunto (incluye Landsat V3-3 y V3-3f), trazadores, observaciones JICA, salinidad superficial, análisis X, 2002 y prueba inversa. Además va `resultados_robustez.md`, que guarda la lectura de las corridas de un año (14-nov).
- **El historial completo de cada uno**, exportado en `docs/historial/*.log` (`git log -p`, con fechas y los identificadores de commit del repo de trabajo). Comprobé que los doce hashes que cita hoy el texto aparecen en esos archivos: 773b9fb, 231696a, 4564b7e, 3907fd7, 7c74c13, a553d4d, 58d3d54, 9f09617, db9a044, 88aa4c9, 87185cd y 2fa5b19.
- **Las salidas posprocesadas** de todos los análisis (`resultados/`) y los resúmenes por miembro de las corridas del mecanismo, robustez, robustez de un año, trazadores, salinidad, térmico, años distintos, 2002 y prueba inversa. Incluye las series del modelo en las estaciones de JICA.
- **El diseño del conjunto**, la malla, el forzamiento ERA5 convertido, la SST de OISST, los sondeos digitalizados, los scripts y los **CSV de las figuras** (`docs/figuras/`).

**Fuera del repo:**
- **Los resúmenes de los 704 miembros y de los 64 con calor** (≈ 2 GB). Van a **Zenodo** con DOI propio, que aún no existe: pon `\todo{DOI Zenodo}`.
- **No redistribuibles, pero los scripts los descargan o los reconstruyen:**
  - el informe JICA 2004 y las tablas transcritas de él (`01b_descargar_jica_vol5.sh` y `obs_jica_transcribir.py`);
  - los escaneos de las cartas, el PDF de los prácticos, ERA5 en bruto, FES2022 y el código de SCHISM (commit 09f407e8).
- El producto de turbidez de Sentinel-2 (repo aparte), como ya dice el texto.

**Qué cambiar en el texto:**
- «the three analysis protocols» → «the analysis protocols».
- Los hashes pueden quedarse, pero di dónde se comprueban: en el historial exportado, no en el historial git del repo público. Si lo prefieres, deja solo las fechas.
- Añade Zenodo para los resúmenes del conjunto.

Propuesta en inglés:

> All inputs are public (Table~\ref{tab:data}); each download is recorded with its date and SHA-256 checksum in the code and data repository (\url{https://github.com/alexmanuel27/Modelo-hidrodin-mico}). The repository holds the scripts, the model configuration, the design of the ensemble, the post-processed outputs of every analysis, the per-member summaries of the mechanism, structural, tracer, salinity, heat-flux, multi-year, 2002 and inverse-test runs, and the data behind every figure. It also holds the analysis protocols, each with its readings fixed before the corresponding runs, together with their complete dated version history (folder \texttt{docs/historial}); the commit identifiers below refer to that history. [frase de commits como ahora]. The per-member summaries of the 704-member ensemble and of the 64-member heat-flux ensemble (about 2~GB) are deposited on Zenodo (\todo{DOI}). Copyrighted sources (the JICA 2004 report, the historical chart scans, the harbour-pilot document) are cited but not redistributed; the repository contains the scripts that download them and transcribe the values used. The Sentinel-2 turbidity product is not part of it: [como ahora].

**Pendiente de Alex, no del texto:** la URL `github.com/alexmanuel27/Modelo-hidrodin-mico` es hoy el remoto del repo de trabajo. Para publicar el repo limpio con ese nombre, Alex tiene que renombrar el de trabajo (privado) y crear el público con el nombre citado. Si el nombre cambia, te aviso.
