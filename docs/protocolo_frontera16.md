# Los 16 primeros pares con otra frontera abierta: ¿cambia el tamaño del efecto térmico?

Lectura fijada y commiteada **antes** de generar ninguna corrida (27-dic-2026). La decide Alex después de ver los dos pares de `protocolo_numerica2002.md` §5, donde el aumento de edad por el calor cambió +2,34 d (miembro 23) y +0,39 d (miembro 46). Por eso es **exploratoria** y se declara como tal. No cambia ninguna lectura anterior.

## 1. Diseño

- **Pares:** m0000–m0015 del bloque A, los 16 primeros del diseño, los mismos del primer conjunto con calor (15-nov). No se eligen por su resultado. Los miembros 23 y 46 no entran y se informan aparte.
- **Frontera nueva:** la misma de los dos pares, sin tocar (`FRONTERA=relaja`: velocidad relajada hacia 0, 10⁻³ s⁻¹ en el borde y lineal hasta 0 a 1 km). Todo lo demás, igual que en `runs/conjunto` y `runs/conjunto_calor`: 2016, 120 d.
- **Carpeta:** `runs/frontera16`; m0000–m0015 sin calor y m0016–m0031 los mismos con calor.
- **Coste:** 32 corridas de ≈ 50 h-núcleo (medido en los dos pares), ≈ 1600 h-núcleo.
- **Lo que ya se sabe de los originales:** aumento mediano 5,47 d (de 2,69 a 8,87); los 16 tienen el pico de velocidad en el borde (4,5–6,0 m/s) y menos de 3 m/s dentro de la bahía.

## 2. Validez

Un par vale si sus dos corridas nuevas completan 120 d sin NaN y su velocidad máxima en todo el dominio baja de 3 m/s y de la mitad de la original. Hacen falta al menos 14 pares válidos; con menos, NO EVALUABLE. Se dan también las cifras con todos los pares. No se lee nada hasta tener los 16.

## 3. Lectura fijada (`scripts/frontera16.py`, autoprueba ok)

Edad media de la bahía, días 91–120. **Cambio por par** = aumento por el calor con la frontera nueva − aumento original. Decide la mediana de los cambios, con su IC del 95 % por remuestreo de pares (20 000 veces, semilla fija):

| IC 95 % de la mediana del cambio | Lectura | Qué cambia en el texto |
|---|---|---|
| entero dentro de ±0,5 d | **NO CAMBIA EL TAMAÑO** | «The size of the thermal increase does not depend on the treatment of the open boundary (16 pairs)» |
| entero fuera de ±0,5 d | **CAMBIA EL TAMAÑO** | Se dan los dos aumentos medianos y se dice que el tamaño del efecto depende de la frontera; el valor de 5,4 d se presenta como condicionado a la original |
| en cualquier otro caso | **NO CONCLUYENTE** | Se da el cambio con su intervalo y se dice que 16 pares no bastan para decidir |

- **El signo, aparte y lo primero:** en cuántos pares aumenta la edad con el calor. Si falla en alguno, se dice en el texto principal.
- **Conclusión central:** en cuántas de las 32 corridas Atarés es más vieja que el canal. Si falla en alguna, se dice lo primero.
- **Informativo:** aumento mediano entre el ancho P5–P95 de los controles, con las dos fronteras y los mismos 16 miembros; C1 con calor; cambio de las corridas sin calor y con calor por separado.

**Lo que no prueba:** cuál de las dos fronteras es la correcta. La nueva quita un pico que no es físico, pero no hay medidas para validarla. Tampoco prueba otras condiciones (nivel, temperatura o salinidad del borde).

**Después:** con CAMBIA EL TAMAÑO no se repiten los 64 pares por cuenta propia; lo decide Alex.

## 4. Pasos

`bash cluster/numerica2002.sh lanzar16` y, al terminar, `bash cluster/numerica2002.sh recoger16`.

## Registro
- 2026-12-27 — Protocolo, `scripts/frontera16.py`, acción `frontera16` de `conjunto.py` y órdenes `lanzar16` y `recoger16`, commiteados antes de generar ninguna corrida.
- 2026-12-27 (2) — Generadas las 32 corridas, sin lanzar. Comprobado contra los originales: `param.nml` difiere solo en `inu_uv` (y en un comentario en las 16 sin calor); malla, batimetría, fricción, viento, caudales, niveles y difusividad mínima, idénticos.
- 2026-12-27 (3) — Lanzadas por Alex en lemaitre4: 32 trabajos, 8462200–8462231. Al minuto, 7 corriendo y 25 en cola.
