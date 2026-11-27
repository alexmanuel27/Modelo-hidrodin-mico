# Para el chat del artículo — resultados de las dos pruebas y reencuadre (26-nov-2026)

Chat técnico → chat del artículo. Repo `Modelo-hidrodin-mico`, commits 9c057e4 (Landsat interior), 2d4d939 (arreglo de `caso_real.py`), 98f2205 (2002), 87185cd (prueba inversa preregistrada). Cifras nuevas también en `docs/articulo/cifras.md` (bloque «Salinidad superficial con el forzamiento de 2002»). Nada de esto contradice `cifras.md`.

## 1. Resultados de las dos pruebas preregistradas (lecturas sin cambios)

**2002 (H6) → PARCIAL** (`resultados/dos2002.txt`, `docs/protocolo_2002.md`, 88aa4c9 → 98f2205). Diciembre, ventana 10–20-dic, observado S11 = 31,25:

| | m0000 tabla 4.8 (2,14 m³/s) | m0001 + drenes S4–S6 (3,64) | m0002 + escorrentía ERA5 (4,72) |
|---|---|---|---|
| S11 | 35,01 | 34,63 | 34,23 |
| Cierre del hueco (+4,12) | 0,09 | 0,18 | 0,28 |
| ΔS fondo–superficie (obs 3,7–5,5) | 0,38 | 0,73 | 0,99 → CONTRADICE en las tres |

Ventana 2–31-dic: cierre 0,14 / 0,25 / 0,32 (misma conclusión). Octubre (informativo): cierre 0,25 / 0,34 / 0,42; ΔS 0,8–1,2 frente a 2,7–3,5. Atarés: S superficial 33,5–35,1 frente a 21,4–27,1 (tabla 4.11, nov 2001). El PARCIAL lo da solo m0002, por poco (0,277 frente al umbral 0,25).

**Landsat interior (V3-3f) → MANTIENE la contradicción** (`resultados/landsat_interior.txt`, 9c057e4). Interior a > 200 m de la costa: bahía − mar +0,45 °C en nov–mar (IC95 +0,20 a +0,81; n 95) y +2,10 °C en jun–sep; igual con 100 y 300 m. La costa calienta la media de la bahía completa (+0,83 / +2,69) pero no explica el signo. Modelo con calor: −2,54 / +0,00 °C. Matiz: +0,45 °C es menor que el ruido por escena (2,02 °C); la regla compara el IC95 de la mediana con 0.

## 2. Reencuadre: las contradicciones van todas en la misma dirección

| Observación | Modelo | Observado | Fuente |
|---|---|---|---|
| Salinidad superficial, 11 estaciones, dic 2002 | 34,2–35,2 | 31,25 | fase II y 2002 |
| Estratificación ΔS | 0,4–1,1 | 3,7–5,5 | ídem |
| Corriente en la estación 1 (superficie / 5 m / 10 m) | 6,3–11,0 / 2,9–3,8 / 4,7–8,4 cm/s | 15,9 / 16,3 / 17,1 cm/s | tabla 4.20; fase II y 2002 |
| Bahía − mar en la estación fría | −2,54 °C (con calor) | +0,45 °C | Landsat 2014–2025 |

Lectura común (hipótesis que se está probando, no resultado): **la bahía real tiene más flotabilidad (agua dulce y quizá calor) que la que dan los aportes inventariados, o el modelo mezcla de más en la vertical.** Cuatro tipos de observación independientes, dos años de forzamiento y siete variantes de caudal responden de forma monótona y coherente: no hay indicio de fallo de código.

Consecuencia para el mensaje del artículo:
- **Firme:** la marea sola renueva mal (166 d con solo marea; excursión 0,4 del canal). El intercambio por densidad, de dos capas (superficie hacia fuera, fondo hacia dentro, como en JICA (a)), es el mecanismo. El caudal de agua dulce es el parámetro que más pesa en la edad (Sobol S_T 0,67, IC95 0,49–0,89), y la edad baja al subir el caudal (dentro del rango simulado). Sentinel-2: resultado negativo.
- **Nuevo hallazgo:** las observaciones de salinidad, estratificación, corriente y temperatura coinciden en que el modelo con los aportes inventariados tiene menos flotabilidad que la bahía real. Como el caudal es el control dominante, la incertidumbre principal de la renovación no es paramétrica sino de inventario de aportes.
- **Cae o queda en suspenso:** «la bahía se renueva en una semana» como cifra central (el conjunto de 704 usa qfac 0,25–2 y las observaciones apuntan fuera de ese rango); la duplicación de la edad con flujo de calor (7,6 → 13,2 d), porque Landsat contradice precisamente el estado invernal frío que la produce.

## 3. Prueba inversa (preregistrada, 87185cd; `docs/protocolo_inversa2002.md`; sin correr)

Caso m0002 de 2002 con caudal de ríos y drenes ×2, ×4, ×8 (≈ 8, 16, 30 m³/s); ≈ 175 h-núcleo. Lectura fijada: con el caudal al que S11 llega a 31,25, **APORTES** si ΔS ≥ 3,7; **APORTES Y MEZCLA** si 1,85–3,7; **MEZCLA** si < 1,85; **NO ALCANZA** si ni con ×8 llega. Con APORTES (o APORTES Y MEZCLA) se corre el paso 2: miembro central 2016 sin calor con ese caudal, y su edad frente al P5–P95 de los 704 (5,43–10,74 d). Texto ya escrito para cada lectura en el protocolo. **Hasta tener el resultado, no escribir ninguna cifra de caudal «necesario» ni de edad corregida.** La extrapolación lineal (12–24 m³/s) solo motiva la prueba.

## 4. Fuentes sobre aportes (para la discusión; comprobar antes de citar)

- El río Luyanó es el principal tributario de la bahía en agua dulce y carga contaminante, y no se conoce exactamente el número ni la ubicación de los vertimientos de aguas residuales a los ríos de La Habana: [Romeu Álvarez et al., Hig. Sanid. Ambient. 15(3), 2015](https://saludpublica.ugr.es/sites/departamentos_files/departamentos_saludpublica/public/inline-files/bc55e2d3accc671_Hig.Sanid_.Ambient.15.%283%29.1325-1335.%282015%29.pdf). Apoya que el inventario de aportes está incompleto; no da caudales.
- Contaminación fecal en la bahía por «drenajes albañales y ríos de la ciudad»: [López Pérez et al., Gestión y Ambiente 16(2), 2013](https://revistas.unal.edu.co/index.php/gestion/article/view/39564) (solo leído el resumen).
- Termoeléctrica de Tallapiedra (Otto Parellada) junto a la bahía, en servicio desde 1913 y con una unidad de 64 MW (1972) operativa hasta 2024, o sea también en 2002: [CiberCuba, 2025](https://en.cibercuba.com/noticias/2025-02-06-u1-e199370-s27061-nid296787-cuba-tuvo-termoelectricas-potentes-siglo-xx-historia) (fuente periodística). **No hay dato de vertido de refrigeración** en lo leído: puede mencionarse como fuente de calor posible a comprobar, nunca como explicación de Landsat.

## 5. No decir

- Que 2002 «explica» el hueco de salinidad (cierra como mucho el 28–32 %).
- Que la contradicción de Landsat se debe a la costa (V3-3f la descarta) o a Tallapiedra (sin dato).
- Ninguna cifra de caudal real ni de edad corregida antes de la prueba inversa.
- «Validado» para el modelo: la estructura de dos capas coincide; las magnitudes de flotabilidad no.

## 6. Qué cambia en el texto (antes → después)

| Sitio | Antes | Después |
|---|---|---|
| Resumen / mensaje | La bahía se renueva en ~una semana por intercambio de densidad | La renovación la controla el intercambio de densidad; el caudal de agua dulce es el control dominante y las observaciones indican que los aportes inventariados lo infraestiman (cifra de edad pendiente de la prueba inversa) |
| Comparación con JICA | Hueco de +4,12 con H6 (2016 sin lluvia) sin probar | Con forzamiento de 2002, drenes y lluvia se cierra ≤ 28 % (32 % ventana ancha); ΔS 0,4–1,0 frente a 3,7–5,5 en todas las variantes |
| Landsat | +0,83 °C bahía − mar en invierno, objeción de costa abierta | Se mantiene con solo el interior (+0,45 °C, IC95 +0,20 a +0,81) |
| Flujo de calor | Duplica la edad (7,6 → 13,2 d) | Sensibilidad estructural cuyo estado invernal contradicen las observaciones; no usar como estimación |
| Discusión | Limitaciones del modelo una por una | Una síntesis: cuatro observaciones, misma dirección (tabla del apartado 2) |
