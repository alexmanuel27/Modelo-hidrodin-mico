# Prueba inversa de 2002: cuánta agua dulce hace falta, y si con eso aparece la estratificación

Lectura fijada y commiteada **antes** de generar ninguna corrida (26-nov-2026). Prueba **exploratoria**, declarada como tal: no cambia ninguna lectura anterior (fase II, `protocolo_2002.md`, V3-3f quedan como están).

## 1. Por qué

Las pruebas contra observaciones salieron mal por separado, pero todas en la misma dirección (`resultados/dos2002.txt`, `salinidad_superficie_faseII.txt`, `landsat_interior.txt`):

| Observación | Modelo | Observado |
|---|---|---|
| S11 dic 2002 (JICA) | 34,2–35,0 | 31,25 |
| ΔS fondo–superficie (b), dic | 0,4–1,0 | 3,7–5,5 |
| Corriente en la estación 1 (tabla 4.20) | 4–11 cm/s | 16–17 cm/s |
| Bahía − mar en estación fría (Landsat, interior) | −2,54 °C (con calor) | +0,45 °C |

Lectura común (hipótesis, no resultado): la bahía real tiene más flotabilidad que el modelo, o el modelo mezcla de más en la vertical. Extrapolando en línea recta las dos tandas de corridas (fase II con 2016: m0001 y m0003; 2002: m0000–m0002), S11 y ΔS piden del orden de 12–24 m³/s de agua dulce, 5–10 veces la tabla 4.8 y fuera del rango del conjunto (qfac 0,25–2). Esa extrapolación es solo la motivación; esta prueba la sustituye por corridas.

## 2. Diseño

- Base: `runs/dos2002/m0002` sin cambios (miembro central, ERA5 + OISST 2002, 1-sep a 31-dic, calor, ríos en la capa superior, ríos + drenes S4–S6 + escorrentía de la lluvia ERA5). Es el caso QFAC 1 (4,71 m³/s de media).
- Tres corridas nuevas, `runs/inversa2002/m000{0,1,2}`: lo mismo con **QFAC 2, 4 y 8** sobre ríos y drenes; la escorrentía de ERA5 no se escala (`caso_real.py`: Q_i·QFAC + C_i·I·A_i). Caudal medio esperado ≈ 8,4 / 15,6 / 30,2 m³/s; el que cuenta es la media de `vsource.th` de cada caso.
- Mismas ventanas, extracción y referencias que `protocolo_2002.md` (dic principal 10–20-dic, sensibilidad 2–31-dic; oct informativo).
- Coste ≈ 175 h-núcleo (como dos2002). Riesgo: con ×8 entra mucho caudal por un solo elemento; si una corrida da NaN, ese caso es «no evaluable» y la lectura usa los demás. No se repite con otros ajustes sin una entrada nueva en el Registro.
- Lo que no prueba: dónde entra el agua que falta (se escala la distribución actual, sobre todo Luyanó y Atarés); el contraste térmico de Landsat (no hay fuentes de calor nuevas); la edad con calor no llega a ser estacionaria en 122 d (dos2002).

## 3. Lectura fijada (diciembre, ventana principal, decide; `scripts/inversa2002.py`, autoprueba ok)

Con los cuatro casos ordenados por caudal Q (QFAC 1, 2, 4, 8), interpolando en ln Q:
- **Q(S11)** = caudal al que S11 llega a 31,25. **ΔS(Q(S11))** = (b) por nodo interpolada a ese caudal. Umbrales de (b) los de las reglas A1: 3,7 (límite inferior observado) y 1,85 (CONTRADICE por debajo).
- **APORTES**: ΔS(Q(S11)) ≥ 3,7. Un mismo caudal reproduce la superficie y la estratificación: los aportes inventariados se quedan cortos.
- **APORTES Y MEZCLA**: 1,85 ≤ ΔS(Q(S11)) < 3,7. Faltan aportes y además el modelo mezcla algo de más.
- **MEZCLA**: ΔS(Q(S11)) < 1,85. La superficie se endulza pero la estratificación no aparece: el problema principal es la mezcla vertical del modelo, no el volumen de agua dulce.
- **NO ALCANZA**: S11 > 31,25 incluso con QFAC 8. El agua que falta no entra donde se escala, o el sesgo tiene otra causa.
- Si la ventana de sensibilidad da otra lectura se escribe «sensible a la ventana»; la lectura principal no cambia. Se informa si S11 baja y ΔS sube de forma monótona con Q.
- Informativo, sin veredicto: octubre con la misma regla; (c) correntímetro de la estación 1 con la regla de la fase II; edad de la bahía de cada caso con su deriva y la edad interpolada a Q(S11) (marcada si algún vecino no es estacionario).

Qué cambia en el texto según la lectura (escrito antes):
- APORTES → «La salinidad y la estratificación observadas se reproducen juntas con ≈ Q(S11) m³/s de agua dulce, N veces los ríos inventariados»; se corre el paso 2.
- APORTES Y MEZCLA → lo mismo, añadiendo que la estratificación sigue algo por debajo; se corre el paso 2 con esa salvedad.
- MEZCLA → «Más agua dulce endulza la superficie pero no estratifica: el modelo mezcla de más en la vertical»; la sensibilidad de la edad a la densidad queda en duda; no hay paso 2 (una prueba de mezcla sería otra entrada).
- NO ALCANZA → «Ni con ocho veces el caudal inventariado se reproduce la superficie»; no hay paso 2.

## 4. Paso 2 (solo con APORTES o APORTES Y MEZCLA)

Miembro central 2016 **sin calor, como los 704**, 120 d, con QFAC = Q(S11) / 2,141 (`conjunto.py paso2_2016`, ≈ 58 h-núcleo; total con el paso 1 ≈ 233 < 300). Lectura: edad media de la bahía frente al P5–P95 de los 704 (5,43–10,74 d): por debajo del P5 → «la renovación con el caudal que piden las observaciones es más rápida que todo el conjunto»; dentro → «dentro del conjunto»; por encima del P95 → «más lenta». Se exige deriva ≤ 0,05 d/d (criterio de equilibrio de los 704); si no, «no estacionaria» y no se da cifra.

## 5. Pasos (Alex)

1. Mac: `CONJ_DIR=runs/inversa2002 CONJ_DIAS=122 CONJ_SEG=20 CONJ_ESCRIBAS=6 CONJ_HORAS=12 CONJ_MARGEN=3 python scripts/conjunto.py inversa2002` (debe acabar en «listo: 3 casos» y sin ERROR).
2. rsync de `runs/inversa2002` a lemaitre4 y `bash lanzar_trabajadores.sh 3`.
3. Al terminar: las cuatro extracciones de `protocolo_2002.md` en `runs/inversa2002/m000N` (N = 0, 1, 2), rsync de vuelta y `python scripts/inversa2002.py` → `resultados/inversa2002.txt`.

## Registro
- 2026-11-26 — Protocolo, `scripts/inversa2002.py` (autoprueba ok; con solo el caso QFAC 1 da «pendiente») y acciones `inversa2002` y `paso2_2016` de `conjunto.py` commiteados antes de generar ninguna corrida.
- 2026-11-28 — Resultado (`resultados/inversa2002.txt`, md5 1f7e4c49fe55ff691e23bfc83a9af35d). Caudal medio 4,71 / 8,35 / 15,63 / 30,19 m³/s (QFAC 1/2/4/8; QFAC 8 = 14 veces la tabla 4.8). Dic principal: S11 34,23 / 33,16 / 32,44 / 31,84; (b) ΔS nodo 0,99 / 2,02 / 2,65 / 3,01. Monótono: sí. S11 no llega a 31,25 (mínimo 31,84) y ΔS no llega a 3,7 → **NO ALCANZA**. Sensibilidad (2–31-dic): NO ALCANZA (S11 mín. 31,92, ΔS máx. 2,86); no es sensible a la ventana. Informativo: octubre APORTES Y MEZCLA (S11 llega a 32,85 con 17,9 m³/s, ΔS ahí 2,33 < 2,7; sensibilidad 19,5 m³/s, 2,30); (c) corriente en la estación 1 casi no cambia con el caudal (sup 7,4→10,5, 5 m 3,0→3,5, 10 m 4,9→7,8 cm/s; r a 5 m 0,18–0,22) → CONTRADICE en los cuatro casos; edad 7,66 / 4,29 / 3,02 / 2,57 d, ninguna estacionaria (deriva +0,12 a +0,26 d/d), no se usa. Texto según la lectura fijada: «Ni con ocho veces el caudal inventariado se reproduce la superficie». No hay paso 2.
