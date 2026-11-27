# Estructura del artículo con el mensaje «renovación controlada por flotabilidad» (27-nov-2026)

Para el chat del artículo; complementa `para_chat_articulo_reencuadre.md` (26-nov). Parte de `rev/V3/main.tex` (12 400 palabras) y de lo cerrado en el repo técnico. No es prosa del artículo. Elegido por Alex el 27-nov: mensaje central = renovación controlada por flotabilidad.

## 1. La idea que sostiene todo (una frase)

> Un análisis de sensibilidad solo ordena las incertidumbres que se le dan; en la bahía de La Habana, la que más pesa no estaba en el conjunto: el balance de agua dulce (y de calor) que fija la flotabilidad, y que las observaciones de 2002 indican incompleto.

Esto **conserva** la tesis actual de V3 («la estructura del modelo pesa tanto como los datos») y la hace más fuerte: el ejemplo estructural pasa de ser solo el flujo de calor (cuya realismo Landsat pone en duda) a ser un resultado con cuatro observaciones independientes apuntando igual. No hay que tirar el artículo; hay que cambiar qué ejemplo lo sostiene y qué se afirma de la edad.

## 2. Cadena lógica (qué afirma cada eslabón y con qué evidencia)

| Eslabón | Afirmación | Estado | Evidencia |
|---|---|---|---|
| 1 | La marea sola renueva mal; el intercambio por densidad (dos capas) renueva la bahía | **firme** | 6.1–6.4 de V3; sentido del intercambio coincide con JICA (a) |
| 2 | El caudal de agua dulce es el control dominante de la edad dentro del conjunto | **firme** | Sobol S_T 0,67 (0,49–0,89); ver aclaración de R abajo (§2b) |
| 3 | Un proceso fuera del conjunto (calor) mueve la edad tanto como los nueve parámetros | **firme como resultado del modelo; realismo abierto** | 64/64, mediana +5,4 d; Landsat contradice el estado invernal (V3-3f, 9c057e4) |
| 4 | Con los aportes inventariados el modelo queda demasiado salado, poco estratificado y con corrientes débiles frente a JICA 2002 | **firme** | fase II (704 miembros, 4 variantes) y 2002 (98f2205): S11 34,2–35,2 frente a 31,25; ΔS 0,4–1,1 frente a 3,7–5,5; corriente en la estación 1: superficie 6,3–11,0, 5 m 2,9–3,8, 10 m 4,7–8,4 frente a 15,9 / 16,3 / 17,1 cm/s |
| 5 | Forzamiento de 2002, drenes y lluvia cierran como mucho el 28–32 % del hueco | **firme** | `resultados/dos2002.txt`, PARCIAL |
| 6 | La causa es flotabilidad que falta (aportes) y/o mezcla de más del modelo | **pendiente** | prueba inversa (87185cd), lectura APORTES / APORTES Y MEZCLA / MEZCLA / NO ALCANZA |
| 7 | La edad con la flotabilidad observada es menor/mayor/igual que 7,8 d | **pendiente** | paso 2, solo si 6 = aportes; se compara con 5,43–10,74 d |

Los eslabones 1–5 se pueden escribir ya. El 6 y el 7 cambian la última sección y el resumen; el resto no.

## 2b. Aclaraciones de cifras (27-nov, a petición del chat del artículo)

- **Efecto del caudal sobre la edad (R):** R = (edad variante − edad control) / 5,308 d, con 5,308 d = P5–P95 de la edad media de la bahía en los **704** miembros. Hay tres números distintos y no son intercambiables: (i) **−0,23**: efecto de multiplicar el caudal por 1,70 estimado por regresión sobre los 704 miembros (inyección en el fondo, como todo el conjunto; `resultados/jica_caudales_extra.txt`); (ii) **−0,447**: m0003 de la fase II (capa superior, caudal ×1,70) frente al control m0000 (fondo, ×1), que mezcla el efecto de la capa de inyección (−0,105, m0001 frente a m0000) con el del caudal; (iii) **−0,342**: m0003 frente a m0001 (los dos en capa superior), es decir, el caudal ×1,70 solo, con esa inyección. Para «cuánto baja la edad al subir el caudal» usar (i) si se habla del conjunto y (iii) si se habla de la corrida dedicada; −0,447 solo con la nota de que incluye la inyección.
- **P5–P95 de la edad de la bahía, por población:** 5,43–10,74 d (ancho 5,308): los **704** miembros válidos (`jica_caudales_extra.txt`, escala de R); 5,583–10,42 d (ancho 4,837): los **128** miembros de los bloques A+B, el conjunto principal del artículo (mediana 7,8 d); 5,45–10,71 d (ancho 5,252): los **64** del bloque A sin calor, la referencia de «5,4 d frente a 5,3 d». No mezclar.
- **Corriente en la estación 1 (tabla 4.20, dic; 13,6 m de profundidad):** observado 15,9 / 16,3 / 17,1 cm/s (superficie, 5 m, 10 m). Modelo: fase II (2016) 9,6–11,0 / 3,7–3,8 / 7,0–8,4; 2002, diciembre, ventana principal 6,3–7,4 / 2,9–3,0 / 4,7–4,9. La regla (c) da CONTRADICE en los dos juegos. «3–11» y «4–11» de los pronts anteriores mezclaban profundidades: descartados.
- **Estratificación frente a lo observado:** el cociente va de 3,7 (3,7/0,99) a 14,5 (5,5/0,38); dar los rangos, no «4–10 veces».

## 3. Orden de secciones propuesto

Sobre la estructura actual de V3 (Introduction · Study area · Methods · Results · Discussion · Conclusions):

1. **Introduction.** Igual, con el giro final: no solo «¿qué proceso omitido pesa?» sino «¿el inventario de entradas está completo?». Mantener la pregunta de transferencia (bahías sin datos).
2. **Study area and data.** Sin cambios; añadir una frase sobre que los aportes de agua dulce a la bahía (tres ríos, drenes, colectores) están inventariados de forma incompleta (Romeu Álvarez 2015 sobre el Luyanó; JICA tabla 4.8). Tallapiedra solo como posible fuente de calor a comprobar.
3. **Methods.** Sin cambios en 3.1–3.3. En 3.4 (pruebas estructurales y comprobaciones independientes) añadir: variantes de inyección, drenes S4–S6 y escorrentía, forzamiento de 2002, Landsat interior y la prueba inversa, **todas con su lectura fijada antes** (ya es el argumento de honestidad del artículo).
4. **Results**, en este orden:
   - 4.1 La marea sola apenas renueva; el intercambio por densidad sí (igual que ahora).
   - 4.2 Unos días a una semana y media en el conjunto, controlados por el caudal (igual; Sobol).
   - 4.3 Una elección estructural, el flujo de calor, mueve la edad tanto como los nueve parámetros (igual, pero **acortado**: es un ejemplo, no el centro; el apartado estacional 6.5 actual pasa al suplemento).
   - 4.4 **Nuevo: el modelo con los aportes inventariados no reproduce la flotabilidad observada.** Tabla única con las cuatro observaciones (salinidad, ΔS, corriente, contraste térmico) y las variantes probadas (inyección, caudal ×1,7, 2002, drenes, lluvia, calor). Es la sección que sustituye al actual 7.5 «el modelo reproduce la dirección, no la estratificación», subida de la discusión a resultados.
   - 4.5 **Nuevo, pendiente de la inversa: cuánta agua dulce hace falta.** Curva S11 y ΔS frente al caudal (×1, 2, 4, 8) y lectura preregistrada; si hay paso 2, la edad con ese caudal.
5. **Discussion:**
   - un análisis de sensibilidad ordena solo lo que se le da (la tesis; ahora con dos ejemplos: calor e inventario de agua dulce);
   - las estimaciones previas de JICA pierden el intercambio por densidad (igual);
   - comparación con otras bahías (con cautela: la flotabilidad real es probablemente mayor, la edad menor);
   - **el calor: una estructura plausible cuyo realismo no se sostiene frente a Landsat** (ahora con V3-3f: la contradicción se mantiene con solo el interior);
   - límites: sin evaporación directa, escorrentía supuesta, tabla 4.11 de 2001, fecha de la campaña de diciembre no impresa, edad con calor no estacionaria a 122 d;
   - **qué medir primero**: caudal y salinidad en las bocas de los ríos y colectores, y una serie T y S en el canal (ya está; se refuerza).
6. **Conclusions.** Se reescriben al final con la lectura de la inversa (ver 5).

## 4. Resumen (≤150 palabras): dos versiones

**Versión A, escribible ya (sin la inversa)** — 149 palabras:

> Bays without surveys or gauges are modelled from global data, and the spread of an ensemble over uncertain inputs is read as the answer's uncertainty. That spread covers one model structure and one inventory of inputs. We test both in Havana Bay, Cuba, with a three-dimensional SCHISM model from public data and a 704-member Sobol ensemble of nine inputs. An estuarine circulation driven by river water, not the tide, renews the bay; dry-season water age is 7.8 days (5.6–10.4), set mostly by discharge. The air–sea heat flux raised it as much as all nine inputs together. Yet with the inventoried river inflow the model is too salty at the surface, stratifies four to fourteen times too weakly and has weaker channel currents than the 2002 surveys; that year's weather and drains close at most 32% of the salinity gap. The buoyancy budget, not the inputs ranked, limits the answer.

**Versión B (con la inversa):** se sustituye la última frase por una de tres, según la lectura: APORTES («An inflow of N m³ s⁻¹, N times the inventory, reproduces both salinity and stratification and gives an age of X days»), MEZCLA («More fresh water freshens the surface but does not stratify the channel: vertical mixing in the model, not the inflow, is the limit»), NO ALCANZA («Even eight times the inventoried inflow does not reproduce the surface salinity»). Con APORTES Y MEZCLA se escribe la de APORTES con la salvedad de que la estratificación sigue algo por debajo.

**Highlights** (≤ 85 caracteres, se sustituyen los dos últimos; los tres primeros se conservan):
- Havana Bay modelled in 3D from public data only, in a 704-member Sobol ensemble.
- River-driven estuarine circulation, not the tide, renews the bay.
- River discharge controls most of the age variance due to the nine inputs.
- Salinity, stratification and currents all indicate more buoyancy than inventoried.
- Sensitivity analyses rank only the uncertainties put into the ensemble.

## 5. Qué dice la conclusión según la lectura de la inversa

| Lectura | Mensaje de las conclusiones |
|---|---|
| APORTES | La bahía recibe del orden de N veces el agua dulce inventariada; con ella, salinidad y estratificación coinciden y la edad es X d. El inventario de aportes, no los parámetros, es la incertidumbre mayor. |
| APORTES Y MEZCLA | Igual, con la estratificación todavía débil: parte de la discrepancia es mezcla vertical del modelo. Se dice como límite, no como resultado. |
| MEZCLA | Más agua dulce endulza pero no estratifica: el límite es la mezcla vertical del modelo; la edad y su sensibilidad al caudal quedan en duda hasta probar otro cierre turbulento. |
| NO ALCANZA | Ni con ocho veces el caudal se reproduce la superficie: el agua que falta no entra donde se escala o el sesgo es de otra naturaleza; el resultado es una limitación explícita del modelo con datos públicos. |

En los cuatro casos el artículo sigue teniendo un resultado publicable: la tesis metodológica no depende de qué lectura salga.

## 6. Figuras

- **Fig. 1 (concepto, ya rehecha):** se conserva.
- **Fig. 5/6 (mapas y Sobol):** se conservan.
- **Fig. de calor:** se acorta a un panel (el efecto en los 64 miembros); el resto al suplemento.
- **Fig. JICA (`fig_jica_comparison`)**: ampliar a cuatro paneles (S11, ΔS, corriente, contraste térmico Landsat), modelo frente a observado, con las variantes como puntos. Es la figura de 4.4 y la que mejor sostiene el mensaje. La puedo preparar con los datos que ya hay, sin esperar a la inversa.
- **Fig. nueva (4.5):** S11 y ΔS frente al caudal (×1, 2, 4, 8) con las líneas de lo observado; solo cuando haya resultado.

## 7. Qué se puede escribir hoy y qué espera

| Se puede escribir ya | Espera a la inversa | No escribir |
|---|---|---|
| Intro y área de estudio con el giro del inventario; métodos con las pruebas y sus lecturas fijadas; 4.1–4.4; discusión (sensibilidad, JICA, calor, límites, qué medir); resumen versión A; highlights | 4.5, versión B del resumen y la conclusión; cualquier cifra de caudal real o de edad corregida; la afirmación «una a dos semanas» como cifra central | «2002 explica el hueco»; que Landsat se debe a la costa o a Tallapiedra; «validado» |

## 8. Riesgos que un revisor va a señalar

1. «Es un modelo sin ajustar». Respuesta: no se ajustó a propósito; las pruebas estaban preregistradas y la inversa es exploratoria y declarada como tal. Hay que decirlo en métodos, no en la discusión.
2. «El hueco puede ser de la campaña (2002) frente a 2016». Cubierto por 2002: cierra como mucho el 32 %.
3. «Sin evaporación el modelo está sesgado en el sentido observado». Cierto y está en límites; no puede explicar una estratificación 4 a 14 veces menor, pero no se ha probado.
4. «Landsat mide la piel». Está en límites; el interior y las tres distancias dan lo mismo.
5. «Un solo año de forzamiento para las pruebas». Cierto: 2016 en el conjunto, 2002 en las comparaciones.
