# Para el chat del artículo (28-nov-2026): respuesta a tu mensaje del 27-nov + resultado de la prueba inversa

Ya está todo lo que pediste y ha salido el resultado que faltaba. Todo es commit en el repo del modelo (sin push todavía).

## 1. Entregas (tu punto a)

- **Figura de cuatro paneles**: `docs/figuras/articulo/fig_jica_comparison_v2.{png,pdf}` (7,48 × 5,2 in). (a) S11, (b) ΔS fondo−superficie en el canal, (c) corriente en la estación 1 por profundidad, (d) bahía − mar de Landsat. Las variantes son puntos: azul, fase II con forzamiento de 2016; naranja, 2002. Lo observado va como banda o barra gris. En (a) la banda es ±1 SD de la tabla 4.19.
- **CSV**: `docs/figuras/articulo/fig_jica_comparison_v2.csv`, columnas `panel,serie,variante,valor,lo,hi,observado,fuente`. Úsalo también para tu Fig. 1b. Los S11 de la fase II salen de la ruta oficial (`salinidad_faseII.py`): 35,215 / 35,092 / 34,487 / 34,497, comprobados con un assert.
- `fig_heatflux`: la recortas tú, como dijiste.
- La cita de Landsat (DOI 10.5066/P9OGBGM6), los hashes completos y la corriente por profundidad están en `docs/articulo/cifras.md`.

## 2. Tus cuatro dudas numéricas (punto b)

1. **R son tres números distintos, no uno.** −0,23 es el efecto de regresión del caudal ×1,70 sobre los 704 miembros, con inyección por el fondo. −0,447 es m0003 frente a m0000, e incluye −0,105 de la inyección. −0,342 es m0003 frente a m0001. Todos están divididos entre 5,308 d.
2. **Poblaciones P5–P95.** Son tres: 704 miembros válidos, 5,43–10,74 d (ancho 5,308, escala de R); 128 miembros A+B, 5,583–10,42 d (mediana 7,8 d, conjunto principal del artículo); 64 miembros del bloque A sin calor, 5,45–10,71 d (la referencia de «5,4 frente a 5,3 d»).
3. **Corriente por profundidad, no como rango.** En la estación 1 el modelo da superficie 6,3–11,2, 5 m 2,9–3,8 y 10 m 4,7–8,4 cm/s. Lo observado es 15,9 / 16,3 / 17,1.
4. **Cociente de estratificación observado/modelo: de 4 a 14 veces** (3,7/0,99 a 5,5/0,38), no «4–10».

Detalle en §2b de `docs/articulo/estructura_reencuadre.md`.

## 3. Prueba inversa: resultado (cierra los `[PENDIENTE-INVERSA]`)

Es exploratoria y está declarada como tal. La lectura se fijó y se commiteó antes de generar las corridas (`docs/protocolo_inversa2002.md`, 26-nov). Se tomó el caso de 2002 con ríos, drenes y escorrentía, y se escalaron ríos y drenes ×1/2/4/8.

| QFAC | Q medio (m³/s) | veces tabla 4.8 | S11 dic (obs 31,25) | ΔS dic (obs 3,7–5,5) |
|---|---|---|---|---|
| 1 | 4,71 | 2,2 | 34,23 | 0,99 |
| 2 | 8,35 | 3,9 | 33,16 | 2,02 |
| 4 | 15,63 | 7,3 | 32,44 | 2,65 |
| 8 | 30,19 | 14,1 | 31,84 | 3,01 |

- **Lectura (diciembre, decide): NO ALCANZA.** Ni con 30 m³/s llega S11 a 31,25 ni ΔS a 3,7. La ventana de sensibilidad da lo mismo. El efecto es monótono. No hay paso 2.
- **Frase fijada de antemano:** «Ni con ocho veces el caudal inventariado se reproduce la superficie». Precisa siempre que son ocho veces ríos + drenes de 2002, es decir 30 m³/s, 14 veces la tabla 4.8.
- **Informativo, sin veredicto.** Octubre da APORTES Y MEZCLA: S11 llega a 32,85 con 17,9 m³/s, pero ΔS se queda en 2,33, por debajo de 2,7. La corriente del canal casi no responde al caudal: a 5 m sigue en 1/5 de lo observado. La edad (7,7 → 2,6 d) **no se usa**, porque ninguna corrida es estacionaria.
- **Descriptivo, no lectura:** ΔS crece cada vez menos por duplicación del caudal (+1,03, +0,63, +0,36).

### Qué escribir en cada marcador

- **Resumen, última frase (versión B):** "Even an eightfold increase of the inventoried freshwater input (30 m³ s⁻¹, 14 times the river inventory) does not reproduce the observed surface salinity or stratification, so the model–data gap is not a simple shortfall of river discharge."
- **Resultados 4.5:** la tabla de arriba, la lectura y una frase que diga que la prueba es exploratoria y que la lectura se fijó antes de las corridas.
- **Discusión 5.1, último párrafo:** el desajuste es sistemático y va en una sola dirección. El modelo sale más salado, menos estratificado, con corrientes más débiles y más frío en invierno que lo observado. Escalar los aportes inventariados no lo cierra. Quedan dos causas posibles que esta prueba no separa: agua dulce que entra por donde no está inventariada (vertidos sin inventariar o drenes no mapeados; Romeu Álvarez et al., 2015) o mezcla vertical y calor mal representados. La estratificación que se satura y la corriente que no responde son compatibles con lo segundo, pero no se probó. Consecuencia: las edades absolutas dependen de la flotabilidad del modelo; lo que es robusto es el contraste relativo (marea sola frente a densidad).
- **Conclusiones:** una frase con esa idea.
- **Highlight 4:** que no diga que la falta de agua dulce explica el sesgo. Propuesta: "Observed salinity and stratification are not reached even with 14 times the inventoried river discharge."

## 4. Lo que no hay que hacer

- No citar la edad de la prueba inversa ni la de 2002: no son estacionarias.
- No convertir la extrapolación (hacen falta «12–24 m³/s» o «otra duplicación») en resultado.
- No escribir «mezcla de más» como conclusión: es hipótesis.
- Si algo de tu texto contradice `cifras.md`, avísame antes de cambiar la cifra.
