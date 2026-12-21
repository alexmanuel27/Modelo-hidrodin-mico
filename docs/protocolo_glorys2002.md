# X2: la salinidad del mar frente a la bocana en 2002. ¿Explica el contorno parte del hueco de salinidad?

Lectura fijada y commiteada **antes** de descargar ningún dato de GLORYS (21-dic-2026; `datos/forzamiento/glorys/` no existía). La pidió el chat del artículo el 3-dic y de nuevo el 21-dic. Prueba **exploratoria** y de primer orden: no es una corrida y no cambia ninguna lectura anterior.

## 1. Por qué

- **El modelo:** el contorno abierto tiene salinidad constante 36 en toda la columna (`caso_real.py`, `TS_BORDE`). Si el mar frente a la bocana estaba más dulce en 2002, el modelo sale salado por el contorno y no por la bahía.
- **Las observaciones:** JICA 2004 no tiene estación exterior en 2002. En 2001, Caleta de San Lázaro da 36,00 (jun) y 36,10 (nov) en superficie (tabla 4.11), lo que no explicaría nada. Pero es otro año y un punto de costa.
- **El hueco:** la mediana de los 704 da S11 35,37 frente a 31,25 observado en diciembre de 2002, un hueco de 4,12. Con el caso de 2002 (dos2002/m0002, S11 34,23) quedan 2,98.

## 2. Datos y métrica

- **GLORYS12V1** (`cmems_mod_glo_phy_my_0.083deg_P1D-m`, variable `so`, medias diarias), 1-sep a 31-dic de 2002, caja 23,16–23,34 N, 82,50–82,20 O, 0–20 m. Descarga con `scripts/descargar_glorys_2002.sh` (credenciales de Copernicus Marine; la ejecuta Alex), que registra tamaño y SHA-256 en `datos/forzamiento/glorys/descargas.tsv` y llama a `scripts/glorys2002.py`.
- **Métrica que decide, S_G:** media horizontal de las celdas de mar de la caja y, de ese perfil, media en la vertical de 0 a 15 m por trapecios. Ventana principal 10–20-dic (la de la observación de diciembre).
  - Por qué de 0 a 15 m y no la superficie: el borde del modelo es uniforme en la vertical, y la bahía importa agua del mar sobre todo por debajo, en la capa inferior del canal (estación 1, 13,6 m). La superficie se da como informativo.
- **Fracción del hueco:** f = (36 − S_G) / 4,12. Es una estimación de primer orden que supone que S11 baja tanto como el borde. Es una **cota superior**, porque una parte del agua de la bahía es dulce y no la toca el borde. También se da f_2002 = (36 − S_G) / 2,98, informativo.
- **Ventana de sensibilidad:** media de 1-sep a 31-dic. Si da otra lectura, se escribe «sensible a la ventana» y la principal no cambia.

## 3. Lectura fijada (`scripts/glorys2002.py`, autoprueba ok)

| f | Lectura |
|---|---|
| < 0,10 (incluye S_G ≥ 36) | CONTORNO NO EXPLICA |
| 0,10–0,25 | CONTORNO MENOR |
| > 0,25 | CONTORNO IMPORTANTE |

**Qué cambia en el texto según la lectura (escrito antes):**
- **CONTORNO NO EXPLICA:** «The sea off the entrance in late 2002 (GLORYS12, S_G) is within 0.4 of the model boundary: the boundary explains less than a tenth of the gap».
- **CONTORNO MENOR:** «A boundary at the 2002 sea salinity (S_G) would close at most f of the gap, a first-order upper bound: a minor contribution».
- **CONTORNO IMPORTANTE:** se dice el valor y la fracción como cota superior, y antes de afirmar nada se corre el caso de 2002 con el contorno a S_G (paso 4).

**Lo que X2 no puede decir:** un contorno más dulce y uniforme baja la salinidad de toda la columna y no crea estratificación. Aunque f salga grande, la estratificación que falta (ΔS 0,99 frente a 3,7–5,5) sigue sin explicar.

**Limitaciones:** GLORYS a 1/12° (≈ 9 km) cerca de la costa; en 2002 hay pocos perfiles Argo que asimilar; GLORYS no tiene los ríos de La Habana. Caleta de San Lázaro (2001) se da al lado, como comprobación independiente de orden de magnitud.

## 4. Si sale CONTORNO IMPORTANTE (propuesta; se fija con una entrada nueva en el Registro antes de generar)

Una corrida: dos2002/m0002 sin cambios salvo el borde, con S = S_G redondeada a 0,01, constante en la vertical. Mismas ventanas y extracción que `protocolo_2002.md`. Decide el cierre de S11 respecto a la base, con los umbrales de `protocolo_2002.md` (≥ 0,5 explica; ≥ 0,25 parcial). ΔS se da con la regla A1, y se espera que no cambie (§3). Coste ≈ 60 h-núcleo.

## 5. Pasos (Alex)

1. Una vez: `pip install copernicusmarine && copernicusmarine login`.
2. `bash scripts/descargar_glorys_2002.sh` → `resultados/glorys_2002.txt`. Pegar la salida.

## Registro
- 2026-12-21 — Protocolo y `scripts/glorys2002.py` (autoprueba ok; probado con un NetCDF sintético) commiteados antes de descargar nada. `descargar_glorys_2002.sh` ya no hace el cálculo de c47bb95, que usaba solo la superficie y no tenía lectura: ahora llama a `glorys2002.py`.
