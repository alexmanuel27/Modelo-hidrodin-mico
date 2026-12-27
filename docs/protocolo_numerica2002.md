# N1–N5: difusión numérica y reparto del agua dulce en 2002, y dos pares con otra frontera abierta

Lecturas fijadas y commiteadas **antes** de generar ninguna corrida (26-dic-2026). Las pidió el chat del artículo con el visto bueno de Alex. Son **exploratorias** y se declaran como tales: se diseñaron después de ver los resultados de 2002 y no cambian ninguna lectura anterior (`protocolo_2002.md`, `protocolo_inversa2002.md`, `protocolo_mezcla2002.md`, `protocolo_turbulencia2002.md`).

## 1. Por qué

El modelo no reproduce la estratificación de diciembre de 2002 (ΔS 0,99 frente a 3,7–5,5). Quedan dos pistas:
- **El agua dulce entra en otra ensenada.** En las campañas publicadas (JICA, junio y noviembre de 2001; López Pérez et al. 2013, noviembre de 2010) la superficie más dulce está siempre en Atarés, entre 3,5 y 14,2 unidades menos que Guasabacoa. En la base la diferencia Guasabacoa − Atarés es −0,31 (10–20-dic).
- **La difusión numérica en zonas someras.** Con `h_tvd = 5` el transporte horizontal es upwind en el 53 % del área de la bahía (`resultados/upwind_v5.csv`). La variante (b) de X1 cambió a la vez WENO y `h_tvd`, y no fue evaluable por coste.

Aviso escrito antes: con QFAC 2 los drenes ya llevaban 3,0 m³/s, más que en N4, y ΔS se quedó en 2,02. Mover el agua a los drenes, por sí solo, probablemente no basta.

## 2. Casos

**Base:** `runs/dos2002/m0002` sin cambios (miembro central, ERA5 + OISST 2002, 122 d, calor, ríos en la capa superior, ríos + drenes + escorrentía, 4,71 m³/s). Corridas en `runs/numerica2002`, con las mismas salidas que la base.

| | Carpeta | Cambio |
|---|---|---|
| **N1** transporte menos difusivo | m0000 | `H_TVD=1`, `ITR_MET=3` (o `H_TVD=2`, ver el coste) |
| **N2** resolución vertical | m0001 | `NIVELES=32` |
| **N3** filtro Shapiro más suave | m0002 | `SHAPIRO0=0.1` (hoy 0,5; SCHISM admite de 0 a 0,5) |
| **N4** reparto GEF-PNUD | m0003 | `QFAC_RIOS=0.557` (1,19 m³/s) y `QFAC_DREN=1.651` (2,48 m³/s); escorrentía igual |
| **N5** combinado | m0004 | N4 + el ajuste numérico que más suba ΔS |

- **Coste de N1.** Primero 5 días (1–5-sep) de la base y de N1 en el Mac de Alex, con el mismo ejecutable, la misma malla y el mismo número de procesos; se compara el tiempo de cálculo. Si N1 pasa de 5 veces la base, se prueba `H_TVD=2`; si también pasa, «no evaluable por coste». El límite vale también en el cluster: si un tramo tarda más de 5 veces lo que tardó ese mismo número de días en la base, se para y se aplica la misma regla.
- **N2.** Con `LEVSRC=sup` los ríos entran en la capa superior, que con 32 niveles es la mitad de gruesa. Es parte del cambio.
- **N3.** 0,1 es la quinta parte del valor actual. El filtro estabiliza el esquema de velocidad, así que puede fallar. Antes de lanzarlo se corren 5 días en el Mac. Si N3 se para o da NaN (en el Mac o en el cluster), se repite una sola vez con 0,25; si vuelve a fallar, NO EVALUABLE.
- **N4.** GEF-PNUD (1997), citado por Alcolado-Prieto (2015, tesis, p. 32): 330 000 m³/día (3,82 m³/s); drenes principales 50,7 %, drenes menores 14,1 %, ríos 31,2 %, industrias 4 %. Supuestos: los drenes menores no tienen posición conocida y van a S4–S6; el 4 % industrial se omite; el reparto dentro de los ríos y dentro de los drenes es el de la tabla 4.8 de JICA. No se ha leído el informe original de GEF-PNUD.
- **N5.** Solo si N1 o N2 suben ΔS en 0,5 o más sobre la base (10–20-dic). Se combina N4 con el que más suba de N1, N2 y N3.
- **Tramos de 10 días** (la base, de 20), para que N1 quepa en un trabajo de 12 h. El reinicio entre tramos ya se comprobó.
- **Estabilidad:** si una corrida se para, da NaN o salinidades fuera de [0, 40], es «no evaluable» (fichero `NO_EVALUABLE` con la causa). No se prueban otros valores sin una entrada nueva en el Registro.

## 3. Lecturas fijadas (`scripts/numerica2002.py`, autoprueba ok)

Misma extracción, estaciones, fases y ventanas que `protocolo_2002.md`. **Decide 10–20-dic** (días 100–111); sensibilidad, 2–31-dic (92–122); octubre, informativo. Si la sensibilidad da otra lectura, se escribe «sensible a la ventana» y la principal no cambia.

- **Estratificación** (ΔS por nodo, media de las dos fases): ≥ 3,7 **REPRODUCE**; de 1,85 a menos de 3,7 **PARCIAL**; < 1,85 **NO ES LA CAUSA PRINCIPAL**.
- **Superficie:** S11 frente a 31,25, con las reglas de cierre de `protocolo_2002.md` (≥ 0,50 explica; ≥ 0,25 parcial).
- **Lugar del agua dulce:** salinidad a 0,5 m de Guasabacoa (estaciones 7, 10 y 11) menos la de Atarés (8 y 9), media de las dos fases. Si llega a 3,5, patrón reproducido.
- **Corrientes:** rapidez media en la estación 1 a 0,5, 5 y 10 m frente a 15,9, 16,3 y 17,1 cm/s. Sin umbral.
- **Conclusión central:** edad de Atarés menos la del canal en los días 93–122 (`resumen.json`), más C1 (canal < cuenca < Guasabacoa < Atarés) y C4 (Guasabacoa y Atarés más viejas que la cuenca). Si la diferencia deja de ser positiva, se dice lo primero. **En la base la diferencia es 3,23 d, y C1 y C4 ya no se cumplen**; que fallen en N1–N5 no es un cambio respecto a la base.

**Después:** si algún caso da REPRODUCE, no se sigue: se propone a Alex repetir los pares m0000–m0015 con esa configuración (32 corridas, ≈ 2400 h-núcleo). Si ninguno lo da, se cierra la serie.

## 4. Coste

≈ 58–72 h-núcleo por corrida de 122 d (la base: 72). N2 puede doblarlo y N1 llegar a 5 veces.

## 5. Frontera abierta: dos pares del conjunto de 2016

- **Pregunta:** ¿depende el aumento de edad por el calor del pico de ≈ 6 m/s que aparece en el borde abierto?
- **Miembros: 23 (carta 1879) y 46 (carta 1887).** Regla: entre los 64 del bloque A, con el pico en el nodo 4799 del borde en las dos versiones, más de 5,5 m/s en ambas y menos de 3 m/s dentro de la bahía en ambas, los dos de mayor pico (6,04 m/s los dos). El cambio de edad original de los dos ya se conocía (+6,01 y +5,38 d) y no se usó para elegirlos.
- **Condición alternativa:** relajación de la velocidad hacia 0 junto al borde (`inu_uv = 1`): 10⁻³ s⁻¹ en el borde y lineal hasta 0 a 1 km, la misma banda que ya tiene la esponja de fricción. La marea sigue entrando por la elevación. Todo lo demás, igual.
  - Por qué esta: actúa sobre la velocidad, sea cual sea la causa del pico, que no se conoce (`resultados_robustez.md`, prueba del borde). La de Flather no vale aquí: en SCHISM 09f407e8 exige `iettype = 0` y un nivel medio constante, y quitaría la marea.
- **Corridas:** `runs/frontera2016`, m0000/m0001 = miembro 23 sin/con calor; m0002/m0003 = miembro 46 sin/con calor. 120 d de 2016.
- **Validez:** la alternativa vale si en las dos corridas del par la velocidad máxima de todo el dominio baja de 3 m/s y de la mitad de la original. Si no, ese par es NO EVALUABLE.
- **Lectura** (edad media de la bahía, días 91–120): si el aumento por el calor cambia menos de 0,5 d en los dos pares, la frontera no afecta al resultado pareado. Si cambia más en alguno, se dice tal cual.

## 6. Pasos

1. ~~Mac: prueba de 5 días~~ (sustituida, ver Registro). Mac: arranque corto de cada caso, solo para comprobar que la configuración es válida.
2. Mac: generar `numerica2002` (N1–N4 y reservas) y `frontera2016`; `bash cluster/numerica2002.sh lanzar`.
3. Al terminar: `bash cluster/numerica2002.sh recoger`. Si toca, `bash cluster/numerica2002.sh n5 <ajuste>`.

## Registro
- 2026-12-26 — Protocolo, `scripts/numerica2002.py`, acciones `numerica2002`, `numerica2002_n5`, `numerica2002_coste` y `frontera2016` de `conjunto.py` y variables `QFAC_RIOS`, `QFAC_DREN`, `SHAPIRO0` y `FRONTERA` de `caso_real.py`, commiteados antes de generar ninguna corrida.
- 2026-12-26 (2) — **Cambio de procedimiento, sin tocar reglas ni lecturas y sin ningún resultado visto.** La prueba de coste de 5 días en el Mac se empezó y se paró: el Mac iba a 0,35 pasos/s (memoria saturada) y habría tardado toda la noche; solo llegó a completar unas horas simuladas de la base. El límite de 5 veces la base se aplica directamente en el cluster y de forma automática: cada tramo de 10 días de N1 se corta a los 10 665 s (5 × 213,3 s por día simulado de la base). Si se corta, N1 queda NO EVALUABLE por coste y arranca sola la reserva **N1b** (`H_TVD=2`, m0005), con el mismo límite. Igual con **N3b** (`SHAPIRO0=0.25`, m0007) si N3 se para. Las reservas no corren si no hacen falta. Las cuatro extracciones se hacen solas al terminar cada corrida (`despues.sh`).
- 2026-12-26 (3) — **Generadas, sin lanzar** (falta el acceso a lemaitre4, que pide la contraseña de la clave de Alex). `runs/numerica2002` m0000–m0003, m0005 y m0007, y `runs/frontera2016` m0000–m0003. Comprobado: cada `param.nml` difiere de `dos2002/m0002` solo en lo suyo (`h_tvd` 1 o 2; `shapiro0` 0,1 o 0,25; `lev_tr_source` 32 en N2, que es la capa superior con 32 niveles; N4, ninguno); N4 da 1,193 m³/s de ríos y 2,475 de drenes, 4,74 m³/s de media con la escorrentía (base, 4,71). Los de frontera difieren de los originales solo en `inu_uv` y en formato. En el Mac, N2, N3, N4 y la frontera arrancan sin error (decenas de pasos; no se miró ningún resultado). La lógica de corte y reservas se probó con SCHISM simulado.
- 2026-12-26 (4) — Lanzadas en lemaitre4 por Alex con `bash cluster/numerica2002.sh lanzar`: `numerica2002`, trabajos 8455974–8455978 (el carril 4 es el de N5, aún sin caso), y `frontera2016`, trabajos 8455979–8455982. En cola al lanzar.
- 2026-12-27 — **Resultado parcial (falta N2, en el día 114 de 122).** Lecturas sin cambios; `resultados/numerica2002.{txt,csv}`.
  - **Frontera, lo primero: LA FRONTERA AFECTA al tamaño del efecto térmico en uno de los dos pares.** La alternativa es válida (velocidad máxima de 5,95–6,04 a 0,49–0,71 m/s). El aumento de edad por el calor pasa de 6,01 a **8,35 d (+2,34)** en el miembro 23 y de 5,38 a **5,77 d (+0,39)** en el 46. La regla pedía menos de 0,5 d en los dos.
    - Descriptivo, no lectura: el signo no cambia (la edad aumenta en los dos), Atarés sigue más vieja que el canal en las cuatro corridas y sin calor la edad apenas se mueve (−0,14 y −0,32 d). El cambio está en la corrida con calor. Con la frontera nueva, el miembro 46 con calor deja de cumplir C1 por 0,02 d (Guasabacoa 12,27; cuenca 12,29). En las dos ventanas de 30 días que van del 61 al 120 el miembro 23 cambia +2,94 y +2,34 d, así que no es cosa de una ventana. Con dos pares no se puede decir cuánto cambiaría la mediana de los 64.
  - **N1** (`H_TVD=1`): ΔS 0,98 (base 0,99) → NO ES LA CAUSA PRINCIPAL. Cabía en el coste (102 h-núcleo, 1,4 veces la base); la reserva `H_TVD=2` no corrió.
  - **N3** (Shapiro 0,1): ΔS 0,66 → NO ES LA CAUSA PRINCIPAL. Las corrientes tampoco mejoran (6,2 / 2,8 / 4,8 cm/s; base 7,4 / 3,0 / 4,9). La reserva no corrió.
  - **N4** (reparto GEF-PNUD): ΔS 1,05 → NO ES LA CAUSA PRINCIPAL. Guasabacoa − Atarés pasa de −0,31 a +0,81: el signo es ya el observado, pero lejos de 3,5 → patrón no reproducido.
  - **Atarés − canal** (días 93–122) sigue positiva: base 3,23; N1 4,12; N3 3,32; N4 2,85 d. C1 falla en los tres, como en la base; C4 se cumple solo en N1.
  - **Ventana de sensibilidad:** misma lectura de ΔS en los tres.
  - **N5:** N1 no sube ΔS; depende solo de que N2 llegue a 1,49.
