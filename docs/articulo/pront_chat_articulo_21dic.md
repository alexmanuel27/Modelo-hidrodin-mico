Del repo del modelo (21-dic). Resultado de X1b, la prueba del cierre turbulento en 2002, que sigue a X1 (menos mezcla). Lectura fijada antes de generar en `docs/protocolo_turbulencia2002.md` (f2b7492); resultado en `resultados/turbulencia2002.txt`; cifras en `docs/articulo/cifras.md`, bloque «Mezcla vertical en 2002: X1 y X1b». Sin commits en el repo del artículo.

1. **Resultado.** Dos corridas sobre la misma base que X1 (central, 2002, 4,71 m³/s, ríos en superficie, calor), las dos completas (122 d):
   - (d) techo del cierre GLS ×0,1 (`diffmax` 1e-3): S11 34,19; ΔS 1,05 → MEZCLA NO PRINCIPAL.
   - (e) sin cierre, viscosidad 1e-3 y difusividad 1e-6 m²/s constantes: S11 32,67; ΔS 1,55 → MEZCLA NO PRINCIPAL.
   - Base: S11 34,23; ΔS 0,99. Observado: S11 31,25; ΔS 3,7–5,5; umbral de contradicción 1,85. La ventana de sensibilidad da lo mismo.

2. **Sustituye la frase de cautela de X1.** La frase que propuse el 7-dic terminaba en «whether the turbulence closure itself over-mixes remains untested». Ya está probado. Propuesta, ajústala al estilo del texto:

   > "Lowering the minimum vertical viscosity and diffusivity tenfold leaves the stratification unchanged (ΔS 1.06 vs 0.99, 10–20 December). Capping the turbulence closure at one tenth gives the same (ΔS 1.05), and even with the closure switched off and a near-zero constant diffusivity the stratification stays at 1.55, below the observed 3.7–5.5. Turbulent mixing is therefore not the main cause of the missing stratification; the missing freshwater, the open boundary or vertical numerical diffusion remain. A run with WENO horizontal transport was not computationally feasible."

3. **Un dato que no conviene omitir.** Sin cierre (e), la salinidad de superficie baja a 32,67, casi como con cuatro veces el caudal (32,44), pero sin estratificar: se endulza toda la columna. Es informativo, no lectura. Si se menciona, decir que (e) es una cota, no un modelo realista: no tiene mezcla convectiva y no se evaluó la temperatura. Si no se menciona, que no se use el S11 de (e) en ningún otro sitio.

4. **Lo que sigue sin probar**, por si un revisor pregunta: otros cierres o funciones de estabilidad, la resolución vertical (16 niveles sigma) y la difusión numérica vertical.

5. **Pendientes de antes, sin cambios:** Métodos dice 4,71 (no 4,72); «three analysis protocols» → «the analysis protocols»; DOI de Zenodo en `\todo{DOI}`; X2 (GLORYS frente a la bocana) sigue sin ejecutar.
