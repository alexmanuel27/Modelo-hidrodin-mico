# X1: menos mezcla en el caso de 2002 — ¿aparece la estratificación de diciembre?

Lectura fijada y commiteada **antes** de generar ninguna corrida (3-dic-2026), a petición del chat del artículo (revisión V4). Prueba **exploratoria**, declarada como tal: no cambia ninguna lectura anterior (fase II, `protocolo_2002.md`, `protocolo_inversa2002.md`, V3-3f quedan como están).

## 1. Por qué

La prueba inversa (`resultados/inversa2002.txt`, 28-nov) dio NO ALCANZA. Con ocho veces los ríos y drenes de 2002 (30 m³/s), S11 llega a 31,84 frente al 31,25 observado, y ΔS fondo−superficie llega a 3,01 frente a 3,7–5,5. La estratificación crece cada vez menos con el caudal (+1,03, +0,63, +0,36 por duplicación). Eso es compatible con un modelo que mezcla de más en la vertical, pero no se probó. Esta prueba lo prueba directamente: quita mezcla sin tocar el agua dulce.

## 2. Diseño

- **Base:** `runs/dos2002/m0002` sin cambios: miembro central, ERA5 + OISST 2002, del 1-sep al 31-dic (122 d), con calor, ríos en la capa superior, ríos + drenes S4–S6 + escorrentía de la lluvia ERA5 (4,71 m³/s). Resultado de la base en diciembre (ventana principal): S11 34,23; ΔS por nodo 0,99.
- **Tres corridas nuevas, `runs/mezcla2002/m000{0,1,2}`**, todo igual salvo:
  - **(a)** `DIFFMIN = 1e-7` (×0,1 del valor de todas las corridas, 1e-6). En SCHISM 09f407e8 `diffmin.gr3` acota por abajo **a la vez** la viscosidad (`dfv`) y la difusividad vertical (`dfh`) del cierre GLS (`schism_init.F90`, l. 7399–7400). `diffmax` sigue en 1e-2. El cierre turbulento (k-kl), los 16 niveles S y `xlsc0` no cambian.
  - **(b)** Transporte horizontal **WENO** (`itr_met = 4`, parámetros WENO por defecto del `param.nml` de ejemplo: `ip_weno = 2`, `courant_weno = 0,5`, `nquad = 2`, `ntd_weno = 1`, `epsilon1 = 1e-15`, `epsilon2 = 1e-10`) **con `h_tvd = 1 m`**.
    - Por qué se toca `h_tvd`: SCHISM usa TVD o WENO solo en los elementos cuya profundidad total es ≥ `h_tvd` en los tres nodos. Por debajo usa upwind de primer orden, el esquema más difusivo (`transport_TVD_imp.F90`, l. 251). Con el `h_tvd = 5 m` por defecto, el 42 % de los elementos de la malla (31 % < 3 m, 24 % < 2 m) se queda en upwind, así que cambiar solo `itr_met` dejaría esa parte igual de difusiva.
    - Con 1 m, WENO actúa en casi toda la bahía.
    - **En la vertical, `itr_met = 3` y `4` usan el mismo TVD implícito**: (b) quita difusión numérica horizontal, no vertical.
  - **(c)**, opcional e informativa: (a) con ríos y drenes ×4 (QFAC 4; la escorrentía no se escala, como en la prueba inversa). Se compara con `runs/inversa2002/m0001` (QFAC 4 con la mezcla de base: S11 32,44, ΔS 2,65).
- **Misma extracción y mismas ventanas que `protocolo_2002.md`:** diciembre principal 10–20-dic (días 100–111), sensibilidad 2–31-dic (días 92–122); octubre, informativo.
- **Coste:** ≈ 175 h-núcleo para las tres, como dos2002. WENO puede costar más por el subciclado (`courant_weno = 0,5`); no se ha medido.
- **Estabilidad:** si una corrida se para, da NaN o salinidades fuera de [0, 40], ese caso es «no evaluable». Alex deja un fichero `NO_EVALUABLE` con la causa en su carpeta, y la lectura usa la otra variante. **No se repite con otros ajustes** (otro `h_tvd`, otro `courant_weno`, otro `dt`) sin una entrada nueva en el Registro antes de generar.
- **Lo que no prueba:**
  - otros cierres turbulentos ni otros parámetros de estabilidad (el cierre k-ε y los 32 niveles ya se probaron en la robustez de 2016, para la edad, no para la estratificación);
  - el contorno (salinidad 36 en el borde);
  - dónde entra el agua dulce;
  - la difusión numérica vertical (TVD implícito, igual en todas).

## 3. Lectura fijada (diciembre, ventana principal, decide; `scripts/mezcla2002.py`, autoprueba ok)

Para cada una de **(a)** y **(b)**, con ΔS = (b) por nodo de la ventana y los umbrales de las reglas A1 (3,7 = límite inferior observado; 1,85 = CONTRADICE por debajo):
- **MEZCLA EXPLICA:** ΔS ≥ 3,7.
- **MEZCLA PARCIAL:** 1,85 ≤ ΔS < 3,7.
- **MEZCLA NO PRINCIPAL:** ΔS < 1,85.
- **NO EVALUABLE:** la corrida se para o da NaN (§2).

**Lectura de X1 = la más fuerte de (a) y (b).** Basta con que una de las dos formas de quitar mezcla haga aparecer la estratificación. Si la ventana de sensibilidad da otra lectura, se escribe «sensible a la ventana» y la principal no cambia.

**Informativo, sin veredicto:**
- S11 de cada caso y su cierre del hueco, con las reglas de `protocolo_2002.md`;
- si S11 cae dentro de ±1 DE de la tabla 4.19 en cada fase;
- (c) frente a su referencia QFAC 4;
- octubre con la misma regla;
- correntímetro de la estación 1 con la regla de la fase II.

La edad no se usa: con calor no llega a ser estacionaria en 122 d.

**Qué cambia en el texto según la lectura (escrito antes):**
- **MEZCLA EXPLICA:** «Con menos mezcla el modelo reproduce la estratificación observada: la mezcla del modelo es la causa principal del desajuste vertical». Las edades del conjunto quedan condicionadas a una mezcla que el modelo sobrestima. Una prueba de la edad con menos mezcla sería otra entrada.
- **MEZCLA PARCIAL:** «Con menos mezcla la estratificación sube pero no llega a la observada: la mezcla explica una parte; quedan el inventario de agua dulce o el contorno».
- **MEZCLA NO PRINCIPAL:** «Ni con difusividad y viscosidad mínimas ×0,1 ni con transporte WENO aparece la estratificación: la mezcla del modelo no es la causa principal; quedan el inventario de agua dulce o el contorno».
- **NO EVALUABLE** (las dos): se dice así; no hay lectura.

## 4. Pasos (Alex)

1. Mac: `CONJ_DIR=runs/mezcla2002 CONJ_DIAS=122 CONJ_SEG=20 CONJ_ESCRIBAS=6 CONJ_HORAS=12 CONJ_MARGEN=3 python scripts/conjunto.py mezcla2002`. Debe acabar en «listo: 3 casos» y sin ERROR. Comprobar en `runs/mezcla2002/m0001/param.nml` que `itr_met = 4` y `h_tvd = 1.`, y que `diffmin.gr3` de m0000 vale 1e-7.
2. rsync de `runs/mezcla2002` a lemaitre4 y `bash lanzar_trabajadores.sh 3`.
3. Al terminar: las cuatro extracciones de `protocolo_2002.md` en `runs/mezcla2002/m000N` (N = 0, 1, 2), rsync de vuelta y `python scripts/mezcla2002.py` → `resultados/mezcla2002.txt`.

## Registro
- 2026-12-03 — Protocolo, `scripts/mezcla2002.py` (autoprueba ok; sin corridas da «pendiente»), acción `mezcla2002` de `conjunto.py` y variables `ITR_MET` y `H_TVD` de `caso_real.py` commiteados antes de generar ninguna corrida.
- 2026-12-03 — Generadas y lanzadas en lemaitre4 las tres corridas. Comprobado en el Mac: m0000 itr_met 3, h_tvd 5, diffmin 1e-7, Q 4,71; m0001 itr_met 4, h_tvd 1, diffmin 1e-6, Q 4,71; m0002 itr_met 3, h_tvd 5, diffmin 1e-7, Q 15,63 m³/s.
- 2026-12-07 — (b) WENO con h_tvd 1 m cancelada y declarada no evaluable por coste (más de 9 h de cálculo sin completar un día simulado; 7–10 de 122 días; sin NaN ni fatal.error). Resultado (`resultados/mezcla2002.txt`): dic principal (a) S11 34,24, ΔS 1,06 frente a 0,99 de la base → **MEZCLA NO PRINCIPAL** (sensibilidad: ΔS 1,01, igual). (c) igual que su referencia QFAC 4 (S11 32,45 / ΔS 2,65 frente a 32,44 / 2,65). Aclaración del texto, que no cambia la lectura: WENO no se evaluó, así que la frase fijada se cita sin WENO. Como bajar el mínimo ×10 no cambia nada, el mínimo no actúa donde se decide la estratificación: (a) no prueba que la mezcla calculada por el cierre GLS no sea la causa.
