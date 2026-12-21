# Cifras del artículo: valor en el borrador, valor actual y de dónde sale

**Actualizado el 7-nov-2026; ampliado el 16-nov-2026 con los resultados de calor, Sobol y bordes** (main.tex es del 17-oct; el manuscrito vigente es la V2 de 16-nov, ver `docs/articulo/para_chat_articulo_16nov.md`). Fuente de verdad de cada número que aparece (o aparecerá) en `publication plan/modelo-hidrodin-mico/articulo/main.tex`.
Al cambiar un resultado, se cambia aquí primero; al pasar el número al manuscrito, se marca ✅.

Estado: ✅ final y ya en el manuscrito · 🔁 en el manuscrito pero desactualizado · ⏳ provisional (cambiará) · ➕ falta en el manuscrito

## Área de estudio (sec. 2) y resumen

| Cifra | En main.tex | Valor actual | Fuente | Estado |
|---|---|---|---|---|
| Área de la bahía (incluye canal) | ~5.2 km² | **4.91 km²** | `scripts/batimetria/07_superficies.py` (cartas + costa OSM) | 🔁 |
| Profundidad media | ~9 m | **5.2 (1887) – 5.6 (1879) m** tal cual las cartas; 6.4–7.3 m con dragado | `datos/batimetria/superficies/volumenes_conjunto.json` | 🔁 |
| Volumen | 47 hm³ (tabla 2) | **26–36 hm³** según carta y dragado (central 30) | ídem | 🔁 |
| Canal de entrada | 1530 m, 220–330 m, 12.8 m | igual | Prácticos 2018 | ✅ |
| Marea | "small and mixed, mainly semidiurnal" | Frente a la boca, FES2022 / EOT20: M2 12.2 / 12.6, K1 8.3 / 8.0, O1 8.8 / 8.4, S2 3.9 / 3.8 cm; form factor 1.05 / 1.00 → **mixed**, diurnal ≈ semidiurnal (corregir "mainly semidiurnal"); los dos modelos difieren < 0.4 cm por constituyente y **1,15 cm RMS en el nivel** (9 constituyentes comunes, mismo punto y método que `prisma_marea.py`; `fig_tide`, `scripts/figuras_resultados.py marea`: RMS exacto 1,15 cm, enero 2016 1,16 cm); carrera media 0.29 m (JICA 2004) | `marea_fes2022.py`, `marea_eot20.py` | ⏳ |
| Ríos | — | Luyanó 1.33, Martín Pérez 0.72, Tadeo 0.09 m³ s⁻¹ (total 2.14; CIMAB 2002 en JICA 2004) | `scripts/caso_real.py` (Q_RIOS) | ➕ |
| Retención del agua dulce (literatura) | — | "tiempo de retención del agua dulce ≈ 4 meses" (JICA 2004); el resumen no da el método | JICA 2004, resumen ejecutivo, p. R-7 | ➕ (discusión) |

## Tabla de datos públicos (tab. 1)

| Fila | En main.tex | Corrección |
|---|---|---|
| Costa | "Sentinel-2 water mask" | **OpenStreetMap `natural=coastline`** (instantánea 2026-10-13, ODbL). La máscara S2 no se usó → 🔁 |
| Batimetría | cartas 1889 y 1898 | precisar: levantamientos españoles **hasta 1879 y hasta 1887**, misma carta H.O. n.º 307; 1126 + 1514 sondeos |
| GEBCO | `\todo{ref}` | GEBCO 2026 Grid (citar GEBCO Compilation Group 2026) |
| Marea | FES2022 `\todo{ref}` | FES2022 (doi:10.24400/527896/A01-2024.004) **y EOT20** (Hart-Davis et al. 2021, doi:10.17882/79489, CC BY 4.0, sin registro) |
| Descargas | "literature and Sentinel-2; flows as wide ranges" | **JICA 2004 (tabla 1.1)** para caudales; desembocaduras de OSM `waterway` |
| Marea del conjunto | — | **solo EOT20** en el conjunto, mecanismo y robustez; FES2022 solo para comparar (no redistribuible) |
| SST (solo robustez) | — | ➕ NOAA OISST v2.1 diaria (ERDDAP CoastWatch, dominio público), caja 23,125–23,625 N / 82,875–81,875 W, 13 celdas de mar; ene–abr 2016: 24,5–27,9 °C (`datos/forzamiento/sst/`) |
| Sentinel-2 (evaluación) | `\todo{ref own Sentinel-2 study}` | ➕ entrega del estudio propio en `datos/sentinel2/` (persistencia de anomalías, máscara, focos) |

## Control analítico (sec. 4, tab. 2) — `scripts/prisma_marea.py` → `resultados/prisma_marea.csv`

| Magnitud | En main.tex | Actual (central, P5–P95) | Estado |
|---|---|---|---|
| Volumen | 47 (39–55) hm³ | **30.7 (27.2–34.5)** hm³ | 🔁 |
| Marea | rango supuesto 0.30 (0.20–0.50) m | **días reales de un año EOT20**: mayor llenante 0.33 (0.18–0.50) m, 1.93 llenantes/d | 🔁 |
| Prisma de marea | 1.6 (1.2–2.3) hm³ | **1.6 (0.9–2.5)** hm³ (mayor llenante del día) | 🔁 |
| Fracción renovada | 3.3 (2.6–5.1) % por ciclo | **8.7 (4.1–12.7)** % por día | 🔁 |
| Renovación sin retorno | 16 (10–20) d | **11.6 (7.9–24.5)** d | 🔁 |
| Renovación con retorno + ríos | 34 (18–51) d | **24 (14–47)** d | 🔁 |
| Solo ríos V/Q | — | **136 (83–243)** d (Q 2.14, JICA) | 🔁 |
| Velocidad máx. de marea en el canal | 4.5 (3.2–6.5) cm s⁻¹ | **4.7 (2.7–7.3)** cm s⁻¹ | 🔁 |
| Excursión mareal | 650 (460–920) m | **630 (340–960)** m; 0.41 (0.22–0.63) del canal | 🔁 |
| Figura `fig_prisma_marea.png` | versión vieja | regenerar en inglés con los valores nuevos | 🔁 |

Ojo: el mensaje de main.tex "la excursión es menor que la mitad del canal en todas las muestras" debe pasar a "shorter than the channel in all samples; ≤ 0.63 of its length in 95 %". Valores = mediana (P5–P95) del Monte Carlo, 21-oct-2026 (`resultados/prisma_marea.csv`, columna p50). No mezclar con la columna "central" (todas las entradas en su moda: 30,4 hm³, 11,5 d, 24,4 d, 165 d, 5,1 cm/s, 671 m), que es la que tiene hoy main.tex para el volumen.

## Métodos (sec. 5)

En main.tex (17-oct): 🔁 = el texto tiene el valor viejo.

| Apartado | Cifra actual | Fuente | main.tex |
|---|---|---|---|
| Batimetría | 1126 (1879) + 1514 (1887) sondeos; georreferencia RMS 18 m; registro 1898→1889 residuo mediano 1,2 m; datum incierto 0 a +0,5 m; campo aleatorio exponencial σ = 0,9 m, L = 150 m (variograma de 12 134 diferencias); estado de dragado α ∈ [0, 1] | `docs/00_estado_y_plan.md` §19 | |
| Malla | 4832 nodos, 8941 triángulos; 25 m en el canal (~11 elementos a lo ancho), 40 m en la bahía, ≤ 400 m fuera; ángulo mínimo 12,4°; círculo de 5 km centrado en la boca | `datos/malla/malla_resumen.json` | |
| Vertical | 16 niveles S (h_s = 210 m; profundidad topada a 200 m); 32 solo en una prueba de robustez | `scripts/caso_real.py` | |
| Numérica | dt = 100 s; GLS k-kl (itur = 3, mid = KL, stab = KC); Coriolis; salidas cada 4 h | ídem | |
| Borde abierto | elevación armónica (EOT20, 9 constituyentes); esponja de fricción (Cd → 0,05) y sin viento a < 1 km del borde; sin advección de momento a < 800 m; T = 28 °C y S = 36 fijas | ídem | |
| Densidad | **baroclínico por salinidad en todos los miembros** (ríos con S = 0); temperatura constante, sin flujo de calor; sin evaporación ni precipitación (E − P ~0,1 m³/s en seca, estimación gruesa sin fuente, ~5 % de los ríos) | `caso_real.py`, `docs/protocolo_metricas_conjunto.md` | 🔁 (solo decía densidad en el experimento 3) |
| Edad del agua | módulo AGE; agua nueva = mar abierto **y agua de los ríos** | ídem | |
| Conjunto | Saltelli, N = 64, **d = 9 → 704 miembros** (64 × 11); 9.º parámetro: **caudal de los ríos × 0,25–2** (log-uniforme) sobre 2,14 m³/s; **120 d** desde el 1-ene-2016; marea EOT20 | `scripts/conjunto.py`, `datos/conjunto/diseno.csv` | 🔁 (640, d = 8, 90 d) |
| Métricas | últimos 30 de los 120 d; edad media y p10/50/90 por zona; fracción de volumen con edad > **7, 14 y 30 d**; edad en superficie y fondo del canal; agua dulce en superficie; caudal bruto (ver avisos) | protocolo congelado 27-oct (commit 4564b7e) | 🔁 (solo > 30 d) |
| Equilibrio | deriva de la edad de la bahía ≤ 0,05 d/d en los últimos 10 d; si > 10 % de miembros no llega, se alargan | ídem | |
| Clasificación | robusta ≥ 90 % de los miembros; frágil 10–90 %; rechazada ≤ 10 % (bloques A y B, 2N = 128) | ídem | ➕ |
| Sobol | Jansen S1 y ST; IC 95 % bootstrap (1000); con N = 64 error ~0,1 en ST y ~0,2 en S1 → interpretar ST | `scripts/analisis_conjunto.py` | |
| Cómputo | Lemaitre4 (CÉCI); **7 núcleos por miembro** (4 de cálculo + 3 de escritura: la salinidad es la 3.ª salida 3D); **tramos de 20 d con hotstart** (reinicio comprobado: métricas iguales al 0,01 %); 20 d tardan 0,65–9 h (mediana 1,6 h) según cuántos miembros corren a la vez; **≈ 1,7·10⁵ horas-núcleo asignadas en total** (`sacct -X`, 24-oct a 9-nov, `cluster/horas_nucleo.txt`: incluye conjunto, mecanismo, robustez, pruebas, tramos cortados por tiempo, trabajos cancelados y trabajadores que esperan; reloj de pared × núcleos asignados), de las que **≈ 5,4·10⁴ son el cómputo útil de los 704** (estimación del 9-nov: los 484 miembros completos de la copia de `runs/conjunto/coste.txt` tardan 10,9 h de reloj de media, P5–P95 7,0–15,7 h, × 7 núcleos = 76 h-núcleo por miembro; × 704); mecanismo ≈ 4,4·10² y robustez ≈ 6,4·10² (sin m0005); no cuenta posproceso ni reintentos no registrados; reloj de pared del trabajo × núcleos asignados, no CPU usada ⏳ (repetir al terminar) | `cluster/`, `runs/*/coste.txt`, `docs/00_estado_y_plan.md` (2-nov, 6-nov) | 🔁 (4 + 2 núcleos, 2,7–3,9 h por 90 d) |
| Mecanismo | miembro central (carta 1887, α = 0,5, datum +0,25 m, Cd 0,0025), 1 año 2016, EOT20, 5 tramos de 73 d | `docs/resultados_mecanismo.md` | |
| Robustez | miembro central con ríos, 120 d: cierre k-ε; 32 niveles; difusividad mínima × 10 (10⁻⁵ m²/s); flujo de calor ERA5 (albedo 0,06, Jerlov 7) con borde a 28 °C; **flujo de calor con SST diaria NOAA OISST v2.1 en el borde y como T inicial** ⏳ (corriendo) | `docs/resultados_robustez.md`, `datos/forzamiento/sst/` | ➕ |

## Resultados (sec. 6)

### Mecanismo — firme (`docs/resultados_mecanismo.md`)

Edad media (d, últimos 30 d del año, media de superficie y fondo):

| Zona | Solo marea | + viento | + ríos y densidad |
|---|---|---|---|
| Canal | 35 | 53 | 4,2 |
| Cuenca | 173 | 103 | 6,3 |
| Marimelena | 291 | 102 | 7,1 |
| Guasabacoa | 240 | 115 | 8,1 |
| Atarés | 251 | 118 | 9,6 |
| **Bahía** | **166** | **97** | **6,6** |
| Deriva final (d/d) | +0,36 (sin equilibrio) | +0,09 | −0,03 (equilibrio desde ~día 30) |

**⚠ Dos definiciones de «edad media por zona» en uso (9-nov).** La tabla de arriba es la media simple sobre los nodos de la zona de los mapas de edad en superficie y fondo (promediados en los últimos 30 d); la bahía coincide con la otra definición (166 / 97 / 6,6 d) pero las zonas **no**. La definición del protocolo congelado, la de `resumen.json` (`edad_media_d_*`) y la de la tabla de robustez es la **media ponderada por volumen en los últimos 30 d**:

| Zona | Solo marea | + viento | + ríos y densidad |
|---|---|---|---|
| Canal | 35,6 | 55,5 | 4,0 |
| Cuenca | 170,5 | 103,3 | 6,6 |
| Marimelena | 295,1 | 102,0 | 7,0 |
| Guasabacoa | 211,5 | 113,9 | 7,6 |
| Atarés | 233,3 | 116,7 | 8,9 |
| **Bahía** | **166,2** | **96,7** | **6,6** |

(`runs/mecanismo/m000{0,1,2}/resumen.json`; con ríos coincide con la base de robustez: 4,0 / 6,7 / 7,0 / 7,6 / 8,8 / 6,6.) **Recomendación:** usar esta segunda tabla en el artículo (misma definición que robustez, el protocolo y el conjunto) y decirlo en Métodos. El orden canal < cuenca < Guasabacoa < Atarés se cumple en las dos definiciones y en los tres experimentos; Marimelena sigue siendo la zona frágil (la más vieja con solo marea, algo por debajo de la cuenca con viento, entre cuenca y Guasabacoa con ríos). La figura 7 (`fig_mechanism`) usa la definición ponderada por volumen.

Con densidad: canal 6,5 d en superficie y 1,9 d en el fondo (circulación estuarina); intercambio implícito V/edad ≈ 50 m³/s ≈ 25 veces el caudal de los ríos; coherente con Knudsen (~50–100 m³/s).

**Ojo con la definición:** la edad cuenta el agua de los ríos como agua nueva, así que no es el "tiempo de retención del agua dulce" de JICA. La magnitud comparable es T_f = volumen de agua dulce / caudal de los ríos. **Resultado (8-nov, `scripts/renovacion_dulce.py`, últimos 30 d, V = 30,8 hm³, Q = 2,14 m³/s):** agua dulce media en la bahía 1,1–1,2 % (superficie 2,3–2,5 %, igual que `resumen.json`) → **T_f = 1,8–2,0 d** (robustez base 1,9; k-ε 2,0; mecanismo con 1 año 1,8); **4,2 d** con flujo de calor y borde a 28 °C. Frente a los ~120 d de JICA, unas 60 veces menos. Con ríos solos sin intercambio, V/Q = 136 d (prisma); JICA, con su volumen de 47 hm³, necesitaría Q ≈ 4,5 m³/s para dar 4 meses por V/Q (hipótesis, no se puede afirmar).

### Robustez de la densidad — firme salvo el flujo de calor (`docs/resultados_robustez.md`)

| | Base | k-ε | 32 niveles | Difusividad × 10 | + calor (borde 28 °C) | + calor (SST OISST) |
|---|---|---|---|---|---|---|
| Edad de la bahía (d, días 90–120) | 6,6 | 6,9 | 7,5 | 6,6 | 16,8 (sin equilibrio, deriva −0,10) | **11,2 (sin equilibrio, deriva +0,24; últimos 5 d: 12,7)** |
| Canal sup / fondo (d) | 6,6 / 1,8 | 6,7 / 2,1 | 7,5 / 2,3 | 6,6 / 1,9 | 14,2 / 10,6 | **10,0 / 6,6** (13-nov; media ponderada por área de los nodos del canal en `resumen.npz`, como `analisis_conjunto.py`; reproduce la base 6,6 / 1,8) |

El orden de las zonas no cambia en ninguno (en m0005: canal 7,6 < cuenca 11,8 < Guasabacoa 12,1 < Marimelena 12,9 < Atarés 13,3; C3 y C1 se cumplen). El experimento con calor y borde a 28 °C es sospechoso: la SST real de ene–abr 2016 es 24,5–27,9 °C. **Con la SST real (m0005) el efecto se reduce (11,2 d frente a 16,8) pero no desaparece: la edad sigue ×1,7 sobre la base y no se estabiliza en 120 d (oscila 9–13,5 d en la ventana). La conclusión honesta es que la renovación es robusta a la turbulencia, a la resolución vertical y a la difusividad, y NO a incluir el balance de calor.** **Prolongación a 365 d (15-nov, `robustez_largo.py`, `resultados/robustez_largo.txt`):** con calor la edad **no converge**: últimos 30 d (días 336–365) m0005 15,4 d (deriva +0,55 d/d), m0001 16,7 d (+0,48 d/d); la base 6,57 d, en equilibrio (−0,033 d/d), confirma los 6,6 d de 120 d. Con calor la edad oscila durante el año (m0005: ventana móvil de 30 d entre 5,1 y 21,1 d; medias mensuales de 5,2 a 21,0; 88 de 365 días > 14 d; media de los días 1–120 11,0 d); la base es estable (ventana 4,2–7,6, ningún día > 14 d). Canal sup/fondo m0005 12,6 / 9,9 d. Causa de las oscilaciones sin investigar.

### Sensibilidad numérica a la tolerancia del transporte (13-nov, `cluster/base_eps_resultado.txt`)

Caso central (T0) repetido con `eps1_tvd_imp` = 1e-9 en lugar de 1e-4 (el valor del conjunto): **la edad sube +3,7 a +5,6 % por zona (bahía 6,58 → 6,91 d)**; T_f 1,94 → 1,88 d (−3 %, «1,8–2,0 d» se mantiene); ρ de Sentinel-2 0,450 → 0,449 (se mantiene); R1–R4 iguales. No se sabe cuál de las dos es más exacta. **Escalado aproximado (supone el mismo cambio relativo en todos los miembros; no es una corrida):** bahía 7,8 → 8,2 d, P(> 7 d) 0,68 → 0,76 (sigue frágil), P(> 14 d) bahía 0 → 0 (sigue rechazada), Atarés P(> 14 d) 0,11 → 0,18, C3 0,76 → 0,66 (sigue frágil): **ninguna clase cambia**. Para el texto: incertidumbre numérica de la edad ≈ 5 %, mucho menor que la dispersión del conjunto (P5–P95 5,6–10,4 d).

### Velocidades espurias (S1, 13-nov) — `figuras_resultados.py borde` → `figS_boundary`

En los 704 miembros, la velocidad máxima (media en la vertical, máximo en los 120 d) está en nodos del **borde abierto** en el 94 % (a 4–5 km de la boca, 200 m de fondo): P5–P50–P95 = 4,5 / 6,0 / 6,1 m/s. No se relaciona con la edad de la bahía (Spearman ρ = −0,07). Dentro de la bahía la máxima es 2,0 m/s de mediana (nodo somero de la boca), pero en **68 de 704 miembros pasa de 3 m/s y llega a 6,9 m/s**, en nodos de 0,3–0,5 m de fondo (sobre todo Guasabacoa y Marimelena), en miembros con datum bajo: tocan el límite `rmaxvel` = 5 m/s por componente de SCHISM. Tampoco se relaciona con la edad (ρ = −0,04). **Sensibilidad (fuera del protocolo):** sin los 15 de esos miembros que están en los bloques A+B, la edad de la bahía queda en 7,73 d (P5–P95 5,58–10,40) frente a 7,78 (5,58–10,42), P(> 7 d) 0,69 frente a 0,68, C1 1,00 y C3 0,78 frente a 0,76: ninguna clase cambia. Prueba de 2 días (13-oct, configuración antigua, solo esquinas): con y sin esponja la velocidad del borde cambia × 2 (2,08 → 1,09 m/s) y las cifras de la bahía son idénticas a la décima (marea 14,9 cm; canal 2,5 / 7,7 cm/s; bahía 1,20 cm/s, p99 5,5 cm/s).

### Sentinel-2 — firme, resultado negativo (protocolo congelado 21-oct + control 26-oct)

| Experimento | Campo | ρ Spearman | IC 95 % (bloques) | p por desplazamientos | ρ nulo P95 |
|---|---|---|---|---|---|
| ríos y densidad (prueba principal) | agua dulce en superficie | 0,45 | 0,35–0,54 | 0,16 | 0,61 |
| + viento (secundaria) | edad en superficie | 0,48 | 0,39–0,57 | 0,15 | 0,63 |
| solo marea | edad en superficie | 0,29 | 0,17–0,40 | 0,28 | 0,61 |
| ríos y densidad (secundaria) | edad en superficie | 0,46 | 0,37–0,55 | 0,15 | 0,60 |

Fuentes: `resultados/comparacion_s2/m0002_s2_dulce.json` (principal), `m0002_s2_edad.json` (fila «ríos y densidad · edad»; ρ = 0,465, p = 0,147), `m0001_s2_edad.json` (+ viento), `m0000_s2_edad.json` (solo marea). 8908 píxeles, 145 bloques. Regla registrada: criterio principal cumplido, pero p ≥ 0,05 → **no distinguible del azar espacial**: los dos mapas solo comparten el gradiente boca → cabeceras.

### Conjunto de 704 — resultados (9-nov, 704/704 miembros terminados)

Protocolo congelado (27-oct); `scripts/analisis_conjunto.py` → `resultados/conjunto/`. 704 = 64 × (2 + 9): bloques A y B = **128 miembros** para distribuciones y probabilidades; los AB_i solo entran en Sobol. **117 de 128 están en equilibrio** (|deriva| ≤ 0,05 d/d); las clases son las mismas con solo esos 117. Todo condicional a "densidad solo por salinidad, ene–abr 2016, caudales JICA × 0,25–2 (log-uniforme)".

| Zona | Edad media, últimos 30 d (d): mediana (P5–P95) | P(> 7 d) | P(> 14 d) | P(> 30 d) |
|---|---|---|---|---|
| Canal | 4,6 (3,2–6,4) | 0,02 | 0 | 0 |
| Cuenca | 7,7 (5,6–10,2) | 0,69 | 0 | 0 |
| Marimelena | 8,1 (6,3–10,4) | 0,82 | 0 | 0 |
| Guasabacoa | 9,1 (6,4–12,5) | 0,85 | 0 | 0 |
| Atarés | 10,5 (7,3–14,6) | 0,96 | 0,11 | 0 |
| **Bahía** | **7,8 (5,6–10,4)** | **0,68** | **0** | **0** |

Conclusiones del protocolo (fracción de los 128 miembros que las cumplen): **C1** orden canal < cuenca < Guasabacoa < Atarés 1,00 robusta · **C2** Atarés más vieja que el canal 1,00 robusta · **C3** Marimelena más vieja que la cuenca **0,76 frágil** · **C4** Guasabacoa y Atarés más viejas que la cuenca 1,00 robusta · **C5** edad de la bahía < 30 d 1,00 robusta · **C6** < 120 d (JICA "~4 meses") 1,00 robusta · **C7** canal con superficie más vieja que el fondo 1,00 robusta · **P(edad bahía > 7 d)** 0,68 frágil · **> 14 d** 0 rechazada · **> 30 d** 0 rechazada.

**C8 (Sobol, Jansen, bootstrap 1000, N = 64):** el parámetro con mayor S_T en la edad de la bahía es el **caudal de los ríos (qfac): S_T = 0,67 (IC 95 % 0,49–0,89), S_1 = 0,86 (0,80–0,90)**. Todos los demás tienen S_T ≤ 0,10 (campo de error de la carta, es decir la semilla, 0,095; dirección del viento 0,046; edición de la carta 0,032; el resto ≤ 0,013 y la amplitud de la marea 0,003). Mismo reparto en las cinco zonas (qfac 0,56–0,70). Cautelas: con N = 64 los IC de S_1 de los parámetros sin efecto son de ±0,3 (el estimador resta dos cantidades casi iguales), así que de esos S_1 solo se lee "no distinguible de 0"; S_T(qfac) < S_1(qfac) es ruido del estimador (los IC se solapan; en teoría S_T ≥ S_1); y "S_T del caudal 0,67" no significa que el resto sea irrelevante, solo que no se distingue en este diseño.

**Convergencia de Sobol (14-nov, revisión V1 A2; `scripts/sobol_convergencia.py` → `resultados/conjunto/sobol_convergencia.csv`, `figS_sobol_convergence`; lectura fijada antes en `protocolo_metricas_conjunto.md`):** S_T de la edad de la bahía con N = 16 / 32 / 64: caudal 0,70 [0,49–0,99] / 0,61 [0,40–0,86] / 0,68 [0,49–0,87], primero con cada N y en las cinco zonas. Segundo: con N = 32 y 64 el campo de error de la carta (0,068 [0,029–0,14]; 0,095 [0,058–0,14]); **con N = 16 la dirección del viento** (0,042 [0,016–0,074]) por delante del campo de error (0,032 [0,013–0,060]), con IC solapados. S_1 del caudal 0,86 / 0,84 / 0,86; el resto de S_1 son indistinguibles de 0 con cada N. Comprobación cruzada (S_1 «dado los datos», 8 intervalos de cuantiles, 128 miembros A y B, nula por permutación): caudal 0,83 (P95 de la nula 0,12); C_d 0,13, apenas por encima de su nula (0,105), lo esperable por azar en 1 de 7 pruebas (su S_T es 0,007); el resto por debajo de la nula.

**Conjunto reducido con calor (16-nov; 16 miembros del bloque A con flujo de calor + OISST, 120 d, `scripts/conjunto_calor.py`, `resultados/conjunto_calor.txt`; lectura fijada el 15-nov en `protocolo_metricas_conjunto.md`):** edad de la bahía, mediana y P5–P95, sin calor 7,36 (5,90–10,41) d y con calor 13,77 (9,15–17,74) d, mayor con calor en 16/16 (+5,47 d de mediana), 0/16 en equilibrio con calor (14/16 sin). **Cambian tres clases con n = 16:** C3 frágil (0,69) → robusta (1,00); P(>7 d) frágil (0,56) → robusta (1,00); P(>14 d) rechazada (0,00) → frágil (0,44). C1, C2, C4–C7 siguen robustas. ρ de Spearman con el caudal −0,80 (sin calor −0,91): sigue siendo el parámetro con mayor |ρ|, pero en estos 16 qfac y mfac son casi colineales (ρ = +0,93; ρ parcial del caudal dado mfac −0,39 con calor, −0,62 sin calor), así que no separan los dos. Solo enero–abril de 2016.

**Cifras para la V3 (17-nov, petición X8 del chat del artículo; las comprobables se recalcularon contra `runs/` y `datos/`).**
- *Calor, 64 miembros (`resultados/conjunto_calor64.txt`):* mediana de la bahía 7,57 → 13,20 d; desplazamiento pareado 5,40 d; calor > sin calor en 64/64.
- *Ancho P5–P95 (aclaración, contradice la etiqueta del pedido):* **5,252 d es el ancho de los 64 miembros del bloque A sin calor** (5,45–10,71), el mismo conjunto con el que se compara el calor; **el del conjunto principal de 128 miembros (A + B) es 4,837 d** (5,583–10,42). En el texto, «5,4 d frente a 5,3 d» (5,40 / 5,252 = R 1,03) compara los mismos 64; «4,8 d» es el conjunto de 128. No mezclar.
- *Caudal:* ρ(edad, caudal) con calor −0,79 (sin calor −0,91); parcial −0,79 con la marea fija y −0,13 para la marea con el caudal fijo.
- *Q2:* OISST de 2016, jul–sep 28,3–30,5 °C (28,346–30,458; media 29,8). Comprobado contra `datos/forzamiento/sst/oisst_habana.csv`. Ene–abr, 24,5–27,9 °C.
- *Proxy del mecanismo (`resultados/mecanismo_calor.txt`):* ρ(enfriamiento, crecimiento de la edad) +0,32 con OISST y +0,51 con borde a 28 °C; control sin calor −0,01; parcial con el viento +0,14 (umbral +0,25, no se cumple).
- *Costes medidos (`coste.txt`, tramos × 7 tareas):* conjunto con calor, 64 miembros ≈ 3,1 × 10³ h-núcleo (3.106; ≈ 49 por miembro); tres años completos (365 d) 120 + 133 + 126 ≈ 380 h-núcleo.
- *Aviso:* el Δρ superficie–fondo del canal y la temperatura **no se guardaron** (`iof_hydro` de temperatura, de flujos y de esfuerzo del viento = 0); el mecanismo solo se contrastó con un proxy bulk, no con el flujo de SCHISM.
- *X5 (dado por el chat del artículo, **sin script ni dato en este repo; no verificado aquí**):* ρ = −0,53 (IC −0,68 a −0,33); 6,5 d frente a 4,3 d; ρ relativo −0,12; factor mediano 1,67 (1,40–2,15). Se anota tal cual; el origen del cálculo debe constar en el repo donde se hizo.

**Conjunto con calor de 64 miembros (17-nov; `CALOR_N=64 python scripts/conjunto_calor.py` → `resultados/conjunto_calor64.txt`; lectura fijada 16-nov (4), resultado en el protocolo 17-nov).** Miembros 0–63 (bloque A) con calor + OISST frente a los mismos 64 sin calor, 120 d, últimos 30 d: **mediana de la bahía 7,57 d (P5–P95 5,45–10,71) sin calor y 13,20 d (8,34–18,42) con calor**; mayor con calor en 64/64; diferencia pareada mediana +5,40 d; P(>7 d) 0,66 (42/64) → 0,98 (63/64); P(>14 d) 0,00 (0/64) → 0,42 (27/64); P(>30 d) 0/64 → 0/64; en equilibrio 59/64 → 1/64. Clases sin → con calor: C1 64/64 → 58/64, C2 64/64 → 64/64, C3 49/64 (frágil) → 64/64 (robusta), C4 64/64 → 58/64, C5, C6, C7 64/64 → 64/64; C1 y C4 con calor son 0,906, apenas por encima de 0,90. Caudal con calor: ρ(edad, qfac) = −0,79 (sin calor −0,91), el mayor de los nueve; **separado de la marea**: ρ parcial qfac|mfac −0,79 y mfac|qfac −0,13. **R = 5,40 / 5,25 = 1,03** (diferencia pareada / ancho P5–P95 sin calor de los mismos 64): el efecto del calor es del mismo orden que el rango de los parámetros, no claramente mayor. Sustituye a la comparación «6,4 d frente a 4,8 d» (16 frente a 128 miembros). Con calor ρ(edad, vfac) = −0,35 (descriptivo). **Mecanismo (proxy, 16-nov):** T1 +0,32, T2 +0,75, T3 +0,14; veredicto parcial (`resultados/mecanismo_calor.txt`).

**Calor, cifras para la V2 (16-nov; `scripts/fig_heatflux.py` → `resultados/heatflux_cifras.txt` y `fig_heatflux`; lectura fijada el 14-nov y el 15-nov).** *Año de 365 d, edad de la bahía, serie diaria (base = central sin calor; calor + borde 28 °C = m0001; calor + OISST = m0005):* media anual base 6,45 d, m0001 10,46, **m0005 11,37**. Días con media diaria > 14 d: base 0/365, m0001 119/365, **m0005 88/365**. Media móvil de 30 d: base 4,2–7,6 d (4,2 es el arranque desde edad 0), m0001 4,2–21,1, **m0005 5,1–21,1**. Medias mensuales ene…dic: base 4,2 7,3 6,5 6,6 6,7 6,5 6,4 6,3 6,3 7,3 6,7 6,6; m0001 4,9 11,4 17,1 17,3 9,9 5,4 4,2 4,2 5,1 9,1 20,6 16,7; **m0005 5,2 13,7 13,9 11,4 12,0 9,6 8,4 6,1 8,0 12,1 21,0 15,4** (agosto 6,1 con calor y 6,3 en la base; noviembre 21,0 con calor y 6,7 en la base). *Subconjunto de 16 (miembros 0–15 del bloque A, 120 d):* C1 y C4 con calor 0,94 (15/16 miembros; sin calor 1,00); mediana de la bahía 7,36 → 13,77 d, es decir, un **desplazamiento de las medianas de 6,40 d (13,77 − 7,36 con los decimales sin redondear)**; la **diferencia pareada mediana es +5,47 d** (no es lo mismo: la primera compara medianas de dos conjuntos, la segunda mediana de las diferencias miembro a miembro). *Comparación con el rango del conjunto principal:* P5–P95 de la bahía en el conjunto principal (128 miembros) 5,58–10,42, es decir 4,84 d de ancho (con los mismos 16 sin calor: 5,90–10,41, 4,51 d). Ojo: «6,4 d frente a 4,8 d» compara una mediana de 16 miembros con calor con el ancho P5–P95 de otro conjunto de 128; vale como orden de magnitud, no como una relación entre cantidades homogéneas. *Marea (EOT20 frente a FES2022, mismo punto y método que `fig_tide`):* la mayor diferencia de amplitud por constituyente es 0,37 cm (O1; M2 0,36), así que «como mucho 0,4 cm» es correcto (el «< 0,4» anterior también).

**Lo que NO cubre el conjunto:** el flujo de calor (la sección de robustez de arriba): m0001 da 16,8 d y m0005 11,2 d, los dos sin equilibrio, y m0001 estaría por encima de 14 d. "P(> 14 d) = 0" vale dentro de la estructura del modelo del conjunto, no frente a esa alternativa estructural.

**Sentinel-2 (conjunto, `resultados/comparacion_s2/conjunto_s2_dulce.json`):** ρ > 0 en **128/128** miembros con ríos (mediana 0,447, P5–P95 0,434–0,465) → por el protocolo el resultado es "robusto" (≥ 90 %), pero la dispersión es mínima porque el patrón espacial apenas depende de los parámetros, y el control de desplazamientos del caso central sigue en p = 0,16: **no distinguible del azar espacial** (regla del 26-oct). El control de desplazamientos no se ha repetido por miembro.

Figuras: `fig_ensemble` (5) y `fig_sobol` (6) generadas con estos datos.

### Trazadores por río (fig. 8) — ✅ utilizable desde el 13-nov (T1 aceptado con desviación anotada)

Protocolo congelado 8-nov (`docs/protocolo_trazadores_rios.md`); 4 casos de 120 d, últimos 30 d. **Bloqueo por la regla del protocolo:** el control de la suma de trazadores frente al agua dulce de la salinidad debe dar < 5 % y en T1 da 5,43 % (T0 2,2 %, T2 0,46 %, T3 0,57 %); mientras no se entienda, no se usan resultados. Validación del ejecutable: T0 frente a robustez m0000 0,08–0,18 % en `resumen.json` (pasa). **Diagnóstico del control (10-nov):** los trazadores suman menos agua dulce que la salinidad (−2,2 %, −5,4 %, +0,46 %, −0,57 % en T0–T3; ≈ 0,003–0,012 psu), sin recorte de S > 36 ni agua dulce inicial. **Comprobaciones (10–13-nov, `docs/protocolo_trazadores_rios.md`):** no es el limitador TVD (los tres trazadores suman lo mismo que uno solo, 0,07 %), ni la inyección, ni los reinicios; con la tolerancia del TVD vertical `eps1_tvd_imp` = 1e-9 en lugar de 1e-4 el control de T1 pasa de −5,45 % a +1,67 %, y lo que cambia es sobre todo la salinidad (−6,6 %; trazadores +0,5 %): la tolerancia es relativa al valor del trazador y para S ≈ 36 es laxa. Lectura fijada: «intermedio» (umbral 1 %). T1 recalculado con 1e-9: control 1,67 %, R1–R4 iguales (márgenes casi idénticos), T_i +1,5 a +2,6 %. **Decisión de Alex (13-nov, motivo corregido): se acepta T1 con la desviación anotada; la causa no está identificada (con 1e-9 el control da 1,67 % en T1 pero 4,4 % en T0); la aceptación se apoya en que R1–R4 no cambian en las seis corridas. Se usan los valores de T1 original (1e-4).** La frase en inglés vigente está en `para_chat_articulo_13nov.md` (la de abajo queda superada). Para el texto: «In T1 the tracer-sum check exceeded the 5 % threshold (5.4 %); the mismatch is numerical and comes mainly from the salinity field, whose implicit vertical TVD solve uses a convergence tolerance relative to the tracer value (`eps1_tvd_imp` = 10⁻⁴, i.e. ≈ 0.004 psu for S ≈ 36). Re-running T1 with 10⁻⁹ brought the check to 1.7 % and changed none of R1–R4.» **Aviso para T_f y Sentinel-2:** el agua dulce por salinidad (corridas con 1e-4) puede llevar un error numérico de unos pocos % (−6,6 % en T1 con caudal ×0,25; en el caudal base, sin comprobar, el control de T0 sugiere ~2 %).

| Caso | T_i (d): Luyanó / Martín Pérez / Tadeo | M_i (hm³) | En equilibrio (≤ 1 %/d) |
|---|---|---|---|
| T0 central | 1,97 / 1,69 / 2,52 | 0,226 / 0,105 / 0,020 | no / sí / no |
| T1 caudal × 0,25 | 4,17 / 3,11 / 5,73 | 0,120 / 0,048 / 0,011 | sí / sí / sí |
| T2 caudal × 2 | 1,27 / 1,33 / 1,54 | 0,291 / 0,165 / 0,025 | no / sí / no |
| T3 calor + OISST | 2,84 / 2,41 / 4,96 | 0,326 / 0,150 / 0,040 | sí / sí / no |

Resultado (regla del protocolo: robusta si se cumple en los 4 casos): **R1** (T_i < 7 d) se cumple en los 4 casos (máximo 5,7 d, Tadeo en T1); **R2** (menos agua de los ríos en Atarés que en Guasabacoa) se cumple en los 4 pero con poco margen (Atarés 6–11 % por debajo); **R3** (> 50 % del agua del Luyanó y del Martín Pérez en Guasabacoa + cuenca) se cumple en los 4 (63–64 % y 67–69 %); **R1, R2 y R3 son robustas. R4** (Tadeo sobre todo en Marimelena) **no se cumple en ninguno**: solo 10–15 % de M_Tadeo está en Marimelena y 44–48 % en la cuenca; la conclusión del borrador sobre el Tadeo no se sostiene. Los T_i son mucho menores que el «≈ 4 meses» de JICA (como T_f = 1,8–2,0 d). En los casos sin equilibrio M_i deriva entre −2,3 y +1,5 %/d, así que esos T_i tienen esa incertidumbre añadida.

**T2 y T3 con `eps1_tvd_imp` = 1e-9 (14-nov, `runs/trazadores_eps`):** R1–R4 iguales a las de 1e-4 en los cuatro casos (R1–R3 se cumplen, R4 no). T_i (Luyanó / Martín Pérez / Tadeo): T2 1,58 / 1,62 / 1,79 d (+24 / +22 / +16 %), T3 2,81 / 2,30 / 3,93 d (−1 / −5 / −21 %). Control de la suma con 1e-9: T0 4,4 %, T1 1,67 %, T2 8,5 %, T3 5,8 % (con 1e-4: 2,2 / 5,43 / 0,46 / 0,57 %). **La incertidumbre numérica de T_i no es ~4 %: el rango observado es −21 a +24 %** (decisión de redacción: de Alex). Detalle: `docs/protocolo_trazadores_rios.md` 14-nov (1).

### Avisos sobre el caudal por el canal — no usar como resultado

- **Neto:** −6 a +7 m³/s cuando debería ser ≈ −2,1 → error de ±6 m³/s.
- **Bruto (~70 m³/s):** sale de instantáneas cada 4 h de la velocidad promediada en vertical. Tiene picos de toda la sección de hasta 3–10 veces el cambio de volumen de la bahía (base: máx. 370 m³/s; 32 niveles: máx. 932, por eso da 90). La hipótesis de una oscilación permanente de ~1 h **no se sostiene**: el día 121 con salida cada 10 min (`cluster/hf_caudal.sh`) no tiene varianza por debajo de 2 h (88 % semidiurna); los picos siguen sin explicar (intermitentes). Ese día, la media de |Q| muestreada cada 4 h varía ±15 % según la fase (34,5–46,8 frente a 40,6 m³/s). Además, al promediar en vertical no ve la circulación estuarina. Tampoco usarlo para "el modelo reproduce el prisma".
- **9-nov, repetición desde el hotstart del día 120 (`m0000_hf`, 2 d, cada 10 min; `cluster/hf_caudal_diag.txt`):** esta vez sí hay mucha varianza por debajo de 2 h (46 %; 12 h solo 22 %, pico de 1 h 5 %) y la media de |Q| es 59,8 m³/s (45,6–79,6 según la fase del muestreo de 4 h), distinto del día 121 de la corrida original (40,6). **No cuadra con lo del día 121, y no es un transitorio del reinicio** (repetido el 10-nov con el control nuevo, `cluster/hf_caudal_diag.txt`): el primer día está tranquilo (desviación de los saltos de Q entre instantes de 10 min por bloques de 6 h: 4,3 · 1,5 · 3,1 · 2,6 m³/s) y en el segundo aparecen ráfagas de alta frecuencia (4,8 · **147** · **68** m³/s); solo ese segundo día tiene un 85 % de la varianza por debajo de 2 h, media de |Q| 78,9 m³/s y entre 51 y 116 según la fase del muestreo de 4 h. Es decir, el caudal instantáneo por la sección tiene ráfagas intermitentes de origen no aclarado (sin explicar si son numéricas); el caudal bruto sigue sin usarse como resultado, y su valor depende mucho de la fase del muestreo.

### Salinidad superficial con el forzamiento de 2002 (25-nov; `scripts/dos2002.py` → `resultados/dos2002.txt`; lectura fijada en `docs/protocolo_2002.md`, 88aa4c9)

Hueco de la fase II: mediana de S11 de los 704 = 35,37 frente a 31,25 observado en dic 2002 (+4,12) y 32,85 en oct (+2,52). Corridas de 122 d desde el 1-sep-2002 con ERA5 + OISST 2002, ríos en capa superior: m0000 tabla 4.8 (2,14 m³/s), m0001 + drenes S4–S6 en Atarés (3,64), m0002 + escorrentía de la lluvia ERA5 (4,71 m³/s de media, de `vsource.th`; el 4,72 del registro de generación queda superado; 360 mm en 122 d). **Diciembre (ventana 10–20-dic): S11 35,01 / 34,63 / 34,23; cierre del hueco 0,09 / 0,18 / 0,28; ΔS fondo–superficie 0,38 / 0,73 / 0,99 frente a 3,7–5,5 observado. Conclusión preregistrada: PARCIAL** (solo m0002 pasa de 0,25; con 2–31-dic: 0,14 / 0,25 / 0,32). Octubre: cierre 0,25 / 0,34 / 0,42; ΔS 0,8–1,2 frente a 2,7–3,5. No dar «el hueco se explica por 2002»: se cierra como mucho el 28 % (32 % con la ventana ancha) y la estratificación es 4 a 14 veces menor que la observada (3,7/0,99 a 5,5/0,38) en las tres variantes. No se probó evaporación directa; C y áreas de la escorrentía son supuestos. La edad de 2002 (11,3 / 9,1 / 7,7 d) no es estacionaria (deriva +0,16 a +0,48 d/d): no usarla.

### Landsat y 2002: citas y hashes para Disponibilidad de datos (27-nov; commits del repo de trabajo, privado)

**Datos Landsat:** Landsat 8–9 OLI/TIRS Collection 2 Level-2, producto de temperatura superficial (banda ST_B10, 30 m remuestreada desde los 100 m de TIRS; 234 escenas válidas 2014-01-25 a 2025-12-17: Landsat 8, 175; Landsat 9, 59), leídas del catálogo STAC público de Microsoft Planetary Computer (colección `landsat-c2-l2`, sin registro). Cita recomendada por USGS (página del producto, revisada 2024): *Earth Resources Observation and Science (EROS) Center. (2020). Landsat 8-9 Operational Land Imager / Thermal Infrared Sensor Level-2, Collection 2 [dataset]. U.S. Geological Survey. https://doi.org/10.5066/P9OGBGM6.* La página no da número de versión (solo «Collection 2»). Limitación documentada por USGS: error conocido del producto ST con nubes y sombras de nube (Cook et al., 2014); se descartan relleno, nube, nube dilatada y sombra con QA_PIXEL.

| Qué | Commit (completo) | Fecha |
|---|---|---|
| X3 (V3-3): lectura fijada antes de descargar | `9f09617172b32eb1547376e12afefbab0d857f79` | 17-nov |
| X3: correcciones técnicas de firma de URL (V3-3b, V3-3c; sin cambio de lectura) | `16eef5e71a67019a4fbf69fd942f9e6549a3d30f`, `3830de5a0b61c7a46eb41d70943c22d17dc95bbc` | 17-nov |
| X3: resultado (V3-3d, 234 escenas) | `de77a9850ee1dd3a8601e1ddd3e9d55f1e49ac5f` | 17-nov |
| X3: comparación con el modelo con calor (V3-3e) | `5c52cad01a91443c7dd721961a7349c57587842a` | 22-nov |
| V3-3f (interior): lectura fijada antes de descargar | `db9a044d8bbb267f21504e92fe4343a0aacead95` | 22-nov |
| V3-3f: resultado | `9c057e44c1a21e22cd39e60759423712dab29f1a` | 23-nov |
| 2002: lectura fijada antes de generar | `88aa4c9d117d6f54510d92d48f7b634f89f56f4e` | 22-nov |
| 2002: arreglo de código (sflux; sin cambio de diseño) | `2d4d9392c73707f858fcbf5c4275f5b334e8d9fa` | 24-nov |
| 2002: resultado (PARCIAL) | `98f22056ff769473ed184b6c86e99a867e0a6af0` | 25-nov |
| Prueba inversa: lectura fijada antes de generar | `87185cd884a8c582f972832c8493a95cf0d1cdc7` | 26-nov |
| Prueba inversa: resultado (NO ALCANZA) | `2fa5b1962075f83fad3b387f82581aa7196c60f0` | 28-nov |

Como todos los hashes de este repo, solo se pueden verificar si el repositorio se hace público; en el texto citar la fecha y el protocolo (`protocolo_metricas_conjunto.md` V3-3 y V3-3f; `protocolo_2002.md`; `protocolo_inversa2002.md`).

### Superado (no usar)

Las cifras provisionales del 17-oct que hay en main.tex sec. 6.1 (2 miembros de 90 d, M2 de 0,15 m, sin ríos: edad 28–37 d, 55–76 % del volumen > 30 d, caudal 64–74 frente a 66 del prisma) y el conjunto de 640.

### Prueba inversa de 2002: resultado (28-nov, `resultados/inversa2002.txt`, `protocolo_inversa2002.md`)

Exploratoria y declarada como tal. Ríos y drenes del caso m0002 de 2002 escalados ×1/2/4/8; escorrentía ERA5 sin escalar.

| QFAC | Q medio (m³/s) | veces tabla 4.8 | S11 dic (obs 31,25) | ΔS nodo dic (obs 3,7–5,5) | corriente est. 1 sup / 5 m / 10 m (cm/s; obs 15,9 / 16,3 / 17,1) |
|---|---|---|---|---|---|
| 1 | 4,71 | 2,2 | 34,23 | 0,99 | 7,4 / 3,0 / 4,9 |
| 2 | 8,35 | 3,9 | 33,16 | 2,02 | 9,1 / 3,1 / 7,3 |
| 4 | 15,63 | 7,3 | 32,44 | 2,65 | 9,6 / 3,2 / 7,9 |
| 8 | 30,19 | 14,1 | 31,84 | 3,01 | 10,5 / 3,5 / 7,8 |

- Lectura fijada (dic, decide): **NO ALCANZA**; la sensibilidad (2–31-dic) da lo mismo. Monótono: S11 baja y ΔS sube con Q. No hay paso 2.
- Frase fijada: «Ni con ocho veces el caudal inventariado se reproduce la superficie». Precisar: ocho veces ríos + drenes del caso de 2002 = 30 m³/s de media, 14 veces la tabla 4.8.
- Informativo: octubre APORTES Y MEZCLA (S11 llega a 32,85 con 17,9 m³/s, ×8,3 de la tabla 4.8; ΔS ahí 2,33, por debajo de 2,7). La corriente del canal casi no responde al caudal (a 5 m sigue en 1/5 de la observada). Edad 7,66 / 4,29 / 3,02 / 2,57 d, ninguna estacionaria: **no usar**.
- Descriptivo, no lectura: ΔS crece cada vez menos por duplicación (+1,03, +0,63, +0,36); con 30 m³/s la estratificación sigue en 3,0, por debajo del mínimo observado.

### Mezcla vertical en 2002: X1 y X1b (7 y 21-dic; `resultados/mezcla2002.txt`, `resultados/turbulencia2002.txt`)

Exploratorias y declaradas como tales; base `dos2002/m0002` (4,71 m³/s, ríos en superficie, calor). Diciembre, 10–20-dic; obs. S11 31,25 y ΔS 3,7–5,5; umbral de contradicción 1,85.

| Caso | S11 dic | ΔS nodo dic | Lectura |
|---|---|---|---|
| Base | 34,23 | 0,99 | — |
| (a) DIFFMIN 1e-7 (suelo ×0,1) | 34,24 | 1,06 | MEZCLA NO PRINCIPAL |
| (b) WENO, h_tvd 1 m | — | — | NO EVALUABLE (coste) |
| (c) (a) + QFAC 4 | 32,45 | 2,65 | igual que la inversa QFAC 4 |
| (d) DIFFMAX 1e-3 (techo GLS ×0,1) | 34,19 | 1,05 | MEZCLA NO PRINCIPAL |
| (e) sin cierre: dfv 1e-3, dfh 1e-6 constantes | 32,67 | 1,55 | MEZCLA NO PRINCIPAL |

- Ventana de sensibilidad (2–31-dic): mismas lecturas.
- Frase fijada (e): «Ni quitando casi toda la mezcla turbulenta de sal aparece la estratificación: la mezcla turbulenta no es la causa principal; quedan el agua dulce que falta, el contorno o la difusión numérica vertical». Frase fijada (d): «Recortar el techo del cierre a la décima parte no hace aparecer la estratificación».
- Informativo, no lectura: (e) baja S11 casi como la inversa con QFAC 4 (32,67 frente a 32,44) pero sin estratificar: se endulza toda la columna. Medido el 21-dic (media de las 11 estaciones y del tiempo, 10–20-dic; niveles sup / 5 m / 10 m / medio / fondo): base 34,22 / 35,24 / 35,67 / 34,98 / 35,30; (e) 32,74 / 34,64 / 34,84 / 34,10 / 34,26, o sea el fondo 1,0 más dulce; QFAC 4 32,61 / 34,96 / 35,81 / 34,29 / 35,16, el fondo casi igual que la base. (e) no tiene mezcla convectiva y no se evaluó la temperatura: es una cota, no un modelo realista. Correntímetro est. 1 (sup / 5 m / 10 m, cm/s; obs 15,9 / 16,3 / 17,1): base 7,4 / 3,0 / 4,9; (d) 10,7 / 4,2 / 6,5; (e) 9,5 / 4,4 / 5,8.
- No probado: otros cierres o funciones de estabilidad, la resolución vertical (16 niveles sigma) y la difusión numérica vertical (TVD implícito igual en todas).

### Comprobaciones del 3-dic (revisión V4)

- **Tabla 4.19, diciembre de 2002, superficie:** creciente 32,2 ± 1,0; bajamar 30,3 ± 3,5 (DE entre estaciones). La media 31,25 y la banda de la Fig. S1 (±2,25 = media de las dos DE) salen de ahí. Con fases por separado: QFAC 2 (S11 33,16) cae dentro en bajamar (33,04) y fuera en creciente (33,27 > 33,2); QFAC 4 (32,44) y QFAC 8 (31,84) caen dentro en las dos fases; QFAC 1 (34,23) fuera en las dos. Con la banda de la figura (29,0–33,5), las tres dentro. La DE de bajamar (3,5) es grande: «dentro de ±1 DE» es un criterio flojo.
- **Cierres de 2002 respecto a la variante de 2016 con ríos en superficie** (m0001 de salinidad, S11 35,092; denominador 35,092 − 31,25 = 3,842): 0,022 / 0,121 / 0,225 (tabla 4.8 / + drenes / + escorrentía). Correcto como cálculo. Las cifras oficiales del protocolo usan la mediana de los 704 (35,37; hueco 4,12): 0,088 / 0,180 / 0,277. Si se dan las dos, decir el denominador de cada una.
- **Perfil del canal (22/27, `resultados/analisis_x_perfil.txt`):** son tres miembros del conjunto de 704 (m0000–m0002: forzamiento 2016, 120 d, días 91–120, sin calor, ríos en el fondo, qfac 1,65 / 0,52 / 0,35), no las variantes de la fase II. Se comparan con la tabla 4.11 (Canal de Entrada: junio de 2001 y pleamar y bajamar de noviembre de 2001); 3 niveles × 3 observaciones × 3 miembros = 27.
- **Salinidad del mar fuera de la bahía (JICA 2004, vol. V, tabla 4.11, CIMAB):** no hay estación exterior en 2002. En 2001 hay dos: Caleta de San Lázaro (superficie 36,00 en junio, 36,10 en bajamar de noviembre; 36,3–36,4 en medio y fondo) y Playa del Chivo (35,56 y 35,46 en superficie; está en la desembocadura del colector, no representa mar abierto). Con el borde del modelo a 36, un borde a 36,0–36,1 no explica nada del hueco de 4,12; uno a 35,5 explicaría ≈ 0,12 (estimación de primer orden, no corrida). GLORYS12 para sep–dic de 2002: `scripts/descargar_glorys_2002.sh` (pendiente de que Alex lo ejecute).

## Highlights

- "Tidal excursion is shorter than the entrance channel: the tide alone flushes poorly" → sigue valiendo (0,41 del canal) y ahora lo confirma el modelo (166 d con solo marea).
- Nuevo candidato: "Density-driven exchange from 2 m³/s of river water flushes the bay in about a week, 25 times faster than the tide alone" (firme frente a turbulencia y resolución; pendiente del flujo de calor).

## Nombres de las figuras de resultados a tamaño final (9-nov)

`docs/figuras/articulo/`: `fig_prisma` (control analítico, 190 × 72 mm), `fig_mechanism` (mecanismo, 190 × 72), `fig_robustness` (robustez, **90 × 62**), `fig_sentinel2` (Sentinel-2 con (a)(b) y el nulo de ρ, 190 × 70), `fig_tide` (EOT20 − FES2022, 190 × 70); tras el conjunto: `fig_ensemble` (190 × 72) y `fig_sobol` (190 × 80). PNG a 300 ppp y PDF vectorial (mapas solo PNG). No llevan el número de figura en el nombre porque la numeración difiere entre los documentos (ver `figuras.md`).
