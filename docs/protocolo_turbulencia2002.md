# X1b: el cierre turbulento en el caso de 2002. ¿Puede la mezcla turbulenta explicar la estratificación que falta?

Lectura fijada y commiteada **antes** de generar ninguna corrida (7-dic-2026), decidida por Alex después de X1. Prueba **exploratoria**, declarada como tal: no cambia ninguna lectura anterior (`protocolo_2002.md`, `protocolo_inversa2002.md`, `protocolo_mezcla2002.md`).

## 1. Por qué

- **X1 (`resultados/mezcla2002.txt`, 7-dic):** bajar ×10 la viscosidad y la difusividad **mínimas** deja la estratificación igual (ΔS 1,06 frente a 0,99 de la base). El mínimo no actúa donde se decide la estratificación, que la marca el cierre GLS (k-kl, estabilidad KC). X1 no probó el cierre. WENO no fue evaluable por coste.
- **Prueba inversa (28-nov):** con 30 m³/s de agua dulce, ΔS llega solo a 3,01, y crece cada vez menos con el caudal.

Esta prueba ataca directamente la mezcla que calcula el cierre, de dos maneras.

## 2. Diseño

- **Base:** `runs/dos2002/m0002` sin cambios, como en X1: miembro central, ERA5 + OISST 2002, 122 d, calor, ríos en la capa superior, ríos + drenes + escorrentía ERA5 (4,71 m³/s). Base en diciembre (ventana principal): S11 34,23; ΔS 0,99.
- **Dos corridas, `runs/turbulencia2002/m000{0,1}`:**
  - **(d) Techo del cierre ×0,1:** `DIFFMAX = 1e-3` (todas las corridas usan 1e-2). En SCHISM 09f407e8, `diffmax.gr3` acota por arriba a la vez la viscosidad y la difusividad que calcula GLS (`schism_step.F90`, l. 3326–3327). El mínimo vuelve a 1e-6. Es un recorte plausible del cierre: deja que GLS calcule la mezcla, pero no la deja pasar de 1e-3 m²/s.
  - **(e) Cota sin cierre:** `itur = 0`, con viscosidad constante `dfv0 = 1e-3` y difusividad constante `dfh0 = 1e-6` m²/s en todo el dominio. Con `itur = 0` SCHISM no aplica ni `diffmin` ni `diffmax` (`schism_init.F90`, l. 3643–3644). Es una cota, no un modelo realista: casi no hay mezcla turbulenta de sal ni de calor.
    - La viscosidad no se baja más para no arriesgar la estabilidad del momento.
    - Si (e) no estratifica, la mezcla turbulenta no puede ser la causa principal.
- **Mismas ventanas y extracción que `protocolo_2002.md`:** diciembre principal 10–20-dic (días 100–111) y sensibilidad 2–31-dic (días 92–122); octubre, informativo.
- **Coste:** ≈ 117 h-núcleo para las dos.
- **Estabilidad:** si una corrida se para, da NaN o salinidades fuera de [0, 40], o no completa un día simulado en 6 h de cálculo, ese caso es «no evaluable». Alex deja un fichero `NO_EVALUABLE` con la causa. No se repite con otros valores sin una entrada nueva en el Registro antes de generar.
- **Riesgo conocido de (e):** en diciembre el enfriamiento de la superficie produce convección, y sin cierre no hay mezcla convectiva. Puede quedar agua más fría encima de agua más templada, poco realista o inestable. La extracción de estaciones no guarda la temperatura, así que no se evalúa. Si (e) sale rara, se mira aparte y se informa; no cambia la lectura.
- **Lo que no prueba:**
  - otros cierres o funciones de estabilidad (k-ε ya se probó en la robustez de 2016 para la edad, no para la estratificación);
  - la difusión numérica vertical (el TVD implícito vertical es igual en todas). Si (e) no estratifica, la difusión numérica sigue siendo candidata, junto con el agua dulce y el contorno;
  - la edad. Una prueba de la edad con menos mezcla sería otra entrada.

## 3. Lectura fijada (diciembre, ventana principal; `scripts/turbulencia2002.py`, autoprueba ok)

La regla es la misma que en X1, con ΔS = (b) por nodo y los umbrales A1:

| ΔS | Lectura |
|---|---|
| ≥ 3,7 | MEZCLA EXPLICA |
| 1,85–3,7 | MEZCLA PARCIAL |
| < 1,85 | MEZCLA NO PRINCIPAL |

La corrida se para o da NaN → NO EVALUABLE.

**(e) decide** si la mezcla turbulenta *puede* explicar la estratificación que falta. **(d)** dice si un recorte plausible del cierre basta. Las dos se dan, cada una con su frase. Si la ventana de sensibilidad da otra lectura, se escribe «sensible a la ventana» y la principal no cambia.

**Qué cambia en el texto según la lectura (escrito antes):**

(e), cota sin cierre:
- **MEZCLA EXPLICA:** «Sin mezcla turbulenta de sal el modelo estratifica como lo observado: la mezcla vertical basta para explicar la estratificación que falta».
- **MEZCLA PARCIAL:** «Sin mezcla turbulenta de sal la estratificación sube pero no llega a la observada: la mezcla explica una parte; el resto es agua dulce que falta, el contorno o difusión numérica».
- **MEZCLA NO PRINCIPAL:** «Ni quitando casi toda la mezcla turbulenta de sal aparece la estratificación: la mezcla turbulenta no es la causa principal; quedan el agua dulce que falta, el contorno o la difusión numérica vertical».

(d), techo ×0,1:
- **MEZCLA EXPLICA:** «Con el techo del cierre a la décima parte el modelo ya estratifica como lo observado: el cierre GLS, tal como está configurado, mezcla de más».
- **MEZCLA PARCIAL:** «Con el techo del cierre a la décima parte la estratificación supera el umbral de contradicción pero no llega a la observada: el cierre mezcla algo de más».
- **MEZCLA NO PRINCIPAL:** «Recortar el techo del cierre a la décima parte no hace aparecer la estratificación».

**Informativo, sin veredicto:** S11 y su cierre del hueco, octubre y correntímetro de la estación 1.

## 4. Pasos (Alex)

1. Mac: `CONJ_DIR=runs/turbulencia2002 CONJ_DIAS=122 CONJ_SEG=20 CONJ_ESCRIBAS=6 CONJ_HORAS=12 CONJ_MARGEN=3 python scripts/conjunto.py turbulencia2002`. Debe acabar en «listo: 2 casos». Comprobar en `m0001/param.nml` que `itur = 0`, `dfv0 = 1.e-3` y `dfh0 = 1.e-6`, y que `diffmax.gr3` de m0000 vale 1e-3.
2. rsync de `runs/turbulencia2002` a lemaitre4 y `bash lanzar_trabajadores.sh 2`.
3. Al terminar: las cuatro extracciones de `protocolo_2002.md` en `runs/turbulencia2002/m000N` (N = 0, 1), rsync de vuelta y `python scripts/turbulencia2002.py` → `resultados/turbulencia2002.txt`.

## Registro
- 2026-12-07 — Protocolo, `scripts/turbulencia2002.py` (autoprueba ok; sin corridas da «pendiente»), acción `turbulencia2002` de `conjunto.py` y variables `DIFFMAX`, `ITUR`, `DFV0` y `DFH0` de `caso_real.py` commiteados antes de generar ninguna corrida.
- 2026-12-07 — Generadas y lanzadas en lemaitre4 las dos corridas. Comprobado: m0000 diffmax.gr3 = 0,001; m0001 itur = 0, dfv0 = 1.e-3, dfh0 = 1.e-6.
- 2026-12-21 — Resultado (`resultados/turbulencia2002.txt`). Las dos corridas completaron 122 d con `HECHO`; ninguna `NO_EVALUABLE`. Lectura (dic., ventana principal): **(e) MEZCLA NO PRINCIPAL** (ΔS nodo 1,55) y **(d) MEZCLA NO PRINCIPAL** (ΔS 1,05; base 0,99); la ventana de sensibilidad da lo mismo. Informativo, sin veredicto: (e) baja S11 a 32,67 (cierre del hueco 0,655; base 34,23) sin estratificar, y el fondo también se endulza: 34,26 frente a 35,30 de la base (media de las 11 estaciones, medido el 21-dic; cifras.md); temperatura no evaluada (riesgo de convección declarado en §2). Correntímetro, estación 1: base CONTRADICE, (d) y (e) PARCIAL (r sup 0,67 y 0,60), con la corriente aún en 2/3 de la observada en superficie. Extracción hecha el 21-dic en el nodo de login con Slurm caído (`squeue`: fallo DNS SRV); sin `scancel`: queda comprobar que no quede ningún `bahia_t0`/`bahia_t1` en cola cuando Slurm vuelva.
- 2026-12-26 — Corrección de la entrada del 21-dic: es probable que Slurm no estuviera caído. `squeue` funciona hoy desde una sesión de login (`bash -lc`); el 21-dic se llamó sin ella, y ahí no encuentra su configuración. La cola estaba vacía: no quedaba ningún `bahia_t0`/`bahia_t1`. No afecta a ningún resultado.
