"""Tres comprobaciones con lo ya simulado (sin correr SCHISM). Solo numpy.
1) Indices de Sobol de la edad media con un metamodelo polinomico ajustado a los 704 miembros (contraste de los estimadores de Jansen).
2) Cuantas repeticiones pareadas hacen falta para medir el efecto termico, remuestreando los 64 pares.
3) Parte de cada zona con transporte horizontal upwind: elementos con algun nodo a menos de h_tvd = 5 m (param.nml).
Exploratorio: anadido el 26-dic-2026, despues de ver los resultados.
Uso: python sensibilidad_y_pares_v5.py [raiz_del_repo_tecnico] [carpeta_de_salida] [hgrid.gr3 del caso central]"""
import csv, json, sys
from pathlib import Path
import numpy as np
from numpy.polynomial.legendre import legval

ENT = ["carta", "alfa", "datum", "cd", "vfac", "vrot", "mfac", "qfac"]      # la semilla del campo de error no es una variable ordenada
ZON = ["canal", "cuenca", "Marimelena", "Guasabacoa", "Atares", "bahia"]
B = 1000                                                                    # remuestreos


def terminos():
    """Efecto lineal de cada entrada, caudal hasta grado 3 y cruce de cada entrada con el caudal (17 terminos).
    Entre seis bases probadas (10 a 101 terminos) dio el mayor Q2; con todas, el ST del caudal queda entre 0.80 y 0.83."""
    k = len(ENT); e = lambda i, g=1: tuple(g if a == i else 0 for a in range(k))
    return [e(i) for i in range(k)] + [e(k - 1, 2), e(k - 1, 3)] + [tuple(p + q for p, q in zip(e(i), e(k - 1))) for i in range(k - 1)]


def matriz(X, T):
    leg = lambda x, k: legval(x, np.eye(k + 1)[k] * np.sqrt(2 * k + 1))
    P = {(i, k): (X[:, i] if n == "carta" else leg(X[:, i], k)) for i, n in enumerate(ENT) for k in range(1, 4)}
    return np.column_stack([np.ones(len(X))] + [np.prod([P[i, k] for i, k in enumerate(d) if k], axis=0) for d in T])


def indices(A, y, T):
    c, *_ = np.linalg.lstsq(A, y, rcond=None); r = y - A @ c; res = (r ** 2).sum() / (len(y) - A.shape[1])
    v = c[1:] ** 2; V = v.sum() + res; s1, st = [], []
    for i in range(len(ENT)):
        s1.append(sum(x for x, d in zip(v, T) if d[i] and sum(k > 0 for k in d) == 1) / V)
        st.append(sum(x for x, d in zip(v, T) if d[i]) / V)
    return np.array(s1 + st + [res / V])


def metamodelo(X, y, grupo, rng):
    T = terminos(); A = matriz(X, T); g = np.unique(grupo); yp = np.empty_like(y)
    for f in np.array_split(rng.permutation(g), 16):                         # validacion cruzada: sale entera cada fila base con sus 11 miembros
        t = np.isin(grupo, f); c, *_ = np.linalg.lstsq(A[~t], y[~t], rcond=None); yp[t] = A[t] @ c
    q2 = 1 - ((y - yp) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    filas = {k: np.where(grupo == k)[0] for k in g}
    boot = np.array([indices(A[i], y[i], T) for i in (np.concatenate([filas[k] for k in rng.choice(g, len(g))]) for _ in range(B))])
    return q2, indices(A, y, T), np.percentile(boot, [2.5, 97.5], axis=0), len(T)


def autoprueba():
    rng = np.random.default_rng(0); X = rng.uniform(-1, 1, (704, 8)); X[:, 0] = np.sign(X[:, 0]); g = np.repeat(np.arange(64), 11)
    y = 3 * X[:, 7] + X[:, 1] * X[:, 7] + rng.normal(0, 0.5, 704)            # exacto: V = 3 + 1/9 + 0.25
    q, v, _, _ = metamodelo(X, y, g, rng); V = 3 + 1 / 9 + 0.25
    ok = abs(v[7] - 3 / V) < 0.03 and abs(v[15] - (3 + 1 / 9) / V) < 0.03 and abs(v[-1] - 0.25 / V) < 0.03 and q > 0.85
    q0, v0, _, _ = metamodelo(X, rng.permutation(y), g, rng)                 # control de fallo: salida barajada, no debe quedar ni indice ni Q2
    if not ok or q0 > 0.1 or v0[15] > 0.3: sys.exit(f"autoprueba FALLA: {v[7]:.3f} {v[15]:.3f} {v[-1]:.3f} Q2 {q:.2f}; barajado Q2 {q0:.2f} ST {v0[15]:.2f}")
    print(f"autoprueba ok (exacto S1 {3 / V:.3f}, ST {(3 + 1 / 9) / V:.3f}; salida {v[7]:.3f}, {v[15]:.3f}); barajado Q2 {q0:.2f}")


def main(raiz, sal):
    global B
    b, B = B, 20; autoprueba(); B = b
    D = list(csv.DictReader(open(raiz / "datos/conjunto/diseno.csv"))); rng = np.random.default_rng(20261226)
    R = [json.load(open(raiz / f"runs/conjunto/m{i:04d}/resumen.json")) for i in range(704)]
    X = np.array([[(1.0 if r["carta"] == "1887" else -1.0) if n == "carta" else 2 * float(r["u_" + n]) - 1 for n in ENT] for r in D])
    j = np.array([int(r["j"]) for r in D]); assert [int(r["miembro"]) for r in D] == list(range(704))
    with open(sal / "sobol_metamodelo_v5.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["zona", "Q2", "entrada", "S1", "S1_p2.5", "S1_p97.5", "ST", "ST_p2.5", "ST_p97.5"])
        for z in ZON:
            q2, v, ci, nt = metamodelo(X, np.array([r[f"edad_media_d_{z}"] for r in R]), j, rng); k = len(ENT)
            for i, n in enumerate(ENT): w.writerow([z, f"{q2:.3f}", n] + [f"{x:.3f}" for x in (v[i], *ci[:, i], v[i + k], *ci[:, i + k])])
            w.writerow([z, f"{q2:.3f}", "campo de error y resto", "", "", "", f"{v[-1]:.3f}", f"{ci[0, -1]:.3f}", f"{ci[1, -1]:.3f}"])
            print(f"{z:11s} Q2 {q2:.2f}  caudal S1 {v[k - 1]:.2f} ({ci[0, k - 1]:.2f}-{ci[1, k - 1]:.2f}) ST {v[2 * k - 1]:.2f} ({ci[0, 2 * k - 1]:.2f}-{ci[1, 2 * k - 1]:.2f}); mayor de las demas ST {max(v[k:2 * k - 1]):.2f}; resto {v[-1]:.2f}; {nt} terminos")
    H = [json.load(open(raiz / f"runs/conjunto_calor/m{i:04d}/resumen.json")) for i in range(64)]
    e = lambda r, z: r[f"edad_media_d_{z}"]; base = np.array([e(R[i], "bahia") for i in range(64)]); d = np.array([e(H[i], "bahia") for i in range(64)]) - base
    ancho = np.subtract(*np.percentile(base, [95, 5]))
    orden = np.array([e(h, "canal") < e(h, "cuenca") < e(h, "Guasabacoa") < e(h, "Atares") for h in H])
    print(f"64 pares: mediana {np.median(d):.2f} d, P5-P95 de los controles {ancho:.2f} d; primeros 16: mediana {np.median(d[:16]):.2f} d; orden C1 en {orden.sum()} de 64")
    with open(sal / "pares_necesarios_v5.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["pares", "mediana_p2.5_d", "mediana_p97.5_d", "cociente_p2.5", "cociente_p97.5", "P_todos_aumentan", "P_C1_robusta"])
        for n in (4, 8, 16, 32, 64):
            i = rng.integers(0, 64, (20000, n)); m = np.percentile(np.median(d[i], axis=1), [2.5, 97.5])
            fila = [n, *m, *(m / ancho), (d[i] > 0).all(1).mean(), (orden[i].mean(1) >= 0.9).mean()]; w.writerow([fila[0]] + [f"{x:.2f}" for x in fila[1:]]); print(fila[0], *(f"{x:.2f}" for x in fila[1:]))


def upwind(raiz, sal, malla, h_tvd=5.0):
    """malla: hgrid.gr3 proyectado (m) del caso central."""
    L = open(malla).read().split("\n"); ne, nn = map(int, L[1].split()[:2])
    N = np.array([l.split()[1:4] for l in L[2:2 + nn]], float); E = np.array([l.split()[2:5] for l in L[2 + nn:2 + nn + ne]], int) - 1
    zona = np.load(raiz / "datos/conjunto/posproceso_malla.npz")["zona"].astype(int); assert len(zona) == nn
    (x, y), h = np.moveaxis(N[E][:, :, :2], 2, 0), N[E][:, :, 2]
    a = 0.5 * np.abs((x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (x[:, 2] - x[:, 0]) * (y[:, 1] - y[:, 0])); v = a * h.mean(1)
    z = np.array([np.bincount(k).argmax() for k in zona[E]]); u = h.min(1) < h_tvd
    assert 4.8e6 < a[z > 0].sum() < 5.1e6, "area de la bahia fuera de 4.8-5.1 km2: malla sin proyectar u otra malla"
    with open(sal / "upwind_v5.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["zona", "area_km2", "area_upwind_pct", "volumen_upwind_pct"])
        for n, k in [("bahia", z > 0)] + [(n, z == i + 1) for i, n in enumerate(ZON[:5])]:
            fila = [n, f"{a[k].sum() / 1e6:.2f}", f"{100 * a[k & u].sum() / a[k].sum():.0f}", f"{100 * v[k & u].sum() / v[k].sum():.0f}"]; w.writerow(fila); print("upwind", *fila)


if __name__ == "__main__":
    raiz, sal = Path(sys.argv[1] if len(sys.argv) > 1 else "."), Path(sys.argv[2] if len(sys.argv) > 2 else ".")
    main(raiz, sal); upwind(raiz, sal, sys.argv[3] if len(sys.argv) > 3 else raiz / "runs/robustez/m0000/hgrid.gr3")
