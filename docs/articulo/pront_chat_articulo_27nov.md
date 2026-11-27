# Pront para el chat del artículo (27-nov-2026): avanzar ya, con un resultado pendiente

Pegar este bloque tal cual en el chat del artículo. Adjuntar, si se puede, `para_chat_articulo_reencuadre.md` y `estructura_reencuadre.md` (misma carpeta).

---

Chat técnico → chat del artículo. Sigue trabajando sobre `rev/V3` (EMS, resumen ≤ 150 palabras, highlights ≤ 85 caracteres). Hay un cambio de enfoque y falta **un** resultado (la prueba inversa de 2002, en cola del cluster; previsión: 1-dic). Tú puedes avanzar con casi todo mientras tanto.

**Mensaje central nuevo (elegido por Alex):** la renovación de la bahía la controla la flotabilidad (agua dulce y, en parte, calor); las observaciones de 2002 indican que el inventario de aportes está incompleto; un análisis de sensibilidad solo ordena las incertidumbres que se le dan. La tesis metodológica de V3 se conserva; cambia el ejemplo que la sostiene (antes solo el flujo de calor; ahora también el inventario de agua dulce).

**Resultados nuevos que puedes usar ya (lecturas fijadas antes de ver los datos):**
- *2002 (H6) → PARCIAL.* Diciembre, observado S11 = 31,25. Variantes: tabla 4.8 (2,14 m³/s), + drenes S4–S6 (3,64), + escorrentía de la lluvia ERA5 (4,72). S11 modelo 35,01 / 34,63 / 34,23; cierre del hueco (+4,12) 0,09 / 0,18 / 0,28 (con la ventana ancha 0,14 / 0,25 / 0,32); ΔS fondo–superficie 0,38 / 0,73 / 0,99 frente a 3,7–5,5 (CONTRADICE en las tres). Octubre: cierre 0,25 / 0,34 / 0,42, ΔS 0,8–1,2 frente a 2,7–3,5. Como mucho se cierra el 28 % (32 %) del hueco y la estratificación sale 0,4–1,0 frente a 3,7–5,5 observada. Corrientes en la estación 1 (superficie / 5 m / 10 m): 6,3–11,0 / 2,9–3,8 / 4,7–8,4 cm/s frente a 15,9 / 16,3 / 17,1 observadas.
- *Landsat solo con el interior (> 200 m de la costa) → MANTIENE la contradicción.* Bahía − mar en nov–mar +0,45 °C (IC95 +0,20 a +0,81; n = 95), +2,10 °C en jun–sep; igual con 100 y 300 m. Bahía completa: +0,83 / +2,69. Modelo con calor: −2,54 / +0,00. Matiz: +0,45 °C es menor que el ruido por escena (2,02 °C); la regla compara el IC95 de la mediana con 0.
- Lectura conjunta (hipótesis, no resultado): salinidad, estratificación, corriente y temperatura apuntan a más flotabilidad real que la modelada, o a más mezcla vertical del modelo.

**Qué escribir ahora, en este orden:**
1. Resumen versión A (en `estructura_reencuadre.md` §4, 149 palabras) y los highlights nuevos (se conservan los tres primeros; los dos últimos: «Salinity, stratification and currents all indicate more buoyancy than inventoried» y «Sensitivity analyses rank only the uncertainties put into the ensemble»).
2. Introducción (giro final: ¿el inventario de entradas está completo?) y área de estudio (una frase sobre aportes incompletos; Luyanó como principal tributario y vertimientos sin inventariar, Romeu Álvarez et al. 2015).
3. Métodos: añadir las pruebas nuevas con su lectura fijada antes (inyección de los ríos, drenes y escorrentía, forzamiento de 2002, Landsat interior). La inversa se describe como **exploratoria y preregistrada**.
4. Resultados 4.4 (nuevo): tabla única con las cuatro observaciones que fallan en la misma dirección y las variantes probadas. Acortar el efecto del calor a un panel; el apartado estacional va al suplemento.
5. Discusión: sensibilidad solo ordena lo que se le da (dos ejemplos), JICA, otras bahías con cautela, calor «plausible con realismo abierto» (Landsat), límites, qué medir primero.

**Qué dejar con marcador y no escribir todavía:** Resultados 4.5 (cuánta agua dulce hace falta), las conclusiones, la versión B del resumen y cualquier cifra de caudal real o de edad corregida. Usa el marcador `[PENDIENTE-INVERSA]`. La prueba: caso 2002 con caudal de ríos y drenes ×2, ×4, ×8; lectura APORTES / APORTES Y MEZCLA / MEZCLA / NO ALCANZA según el caudal al que S11 llega a 31,25 y la ΔS a ese caudal. En los cuatro casos hay artículo; las frases de cierre de cada una están en `estructura_reencuadre.md` §5.

**No decir:** que 2002 «explica» el hueco; que la contradicción de Landsat se debe a la costa o a Tallapiedra (sin dato de refrigeración; solo «fuente de calor posible a comprobar»); «validado»; «una a dos semanas» como cifra central; la extrapolación lineal de 12–24 m³/s (solo motiva la prueba y está fuera del rango simulado). No citar la edad de 2002 (11,3 / 9,1 / 7,7 d): no es estacionaria.

**Límites que deben aparecer:** sin evaporación ni lluvia directa (SCHISM sin PREC_EVAP); coeficientes y áreas de escorrentía supuestos; tabla 4.11 de noviembre de 2001; fecha de la campaña de diciembre no impresa (ventana 10–20-dic); un solo año de forzamiento en el conjunto (2016); Landsat mide piel a las ~10:30 con cielo despejado.

**Devuélveme (al chat técnico):** (a) lo que falte de cifras o figuras para lo anterior, con la ruta de la que sale cada número; (b) cualquier cifra que contradiga `docs/articulo/cifras.md`; (c) la lista de marcadores `[PENDIENTE-INVERSA]` abiertos. La figura ampliada de comparación con JICA (cuatro paneles: S11, ΔS, corriente, contraste Landsat) puede prepararla el chat técnico si la pides ahora; no depende de la inversa.
