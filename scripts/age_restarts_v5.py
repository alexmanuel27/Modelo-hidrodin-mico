"""Read the AGE fields retained in the original SCHISM restarts (no model run).
Run from the model project root with NumPy and netCDF4. CSV goes to stdout.
In the V5 release the resulting checkpoint records are already included.
"""
import csv
from pathlib import Path
import sys
import numpy as np
from netCDF4 import Dataset


def fields(ds):
    ds.set_auto_mask(False)
    assert ds["tr_nd"].shape[1:] == (16, 4)
    # Tracer order is T, S, C, alpha. SCHISM stores the moment in seconds.
    return ds["time"][:].item()/86400, ds["eta2"][:], ds["tr_nd"][:, :, 2:4], ds["idry"][:]


def assembled(folder, step, size):
    """Last step has four resident-node files instead of a combined restart."""
    eta = np.full(size, np.nan)
    dry = np.full(size, -1)
    tracers = np.full((size, 16, 2), np.nan)
    for rank in range(4):
        with (folder / f"local_to_global_{rank:06d}").open() as mapping:
            next(mapping)
            next(mapping)
            for _ in range(int(next(mapping))):
                next(mapping)  # element map
            nodes = np.array([int(next(mapping).split()[1]) - 1 for _ in range(int(next(mapping)))])
        with Dataset(folder / f"hotstart_{rank:06d}_{step}.nc") as ds:
            day, elevation, values, dry_nodes = fields(ds)
            assert day * 864 == step and len(nodes) == len(elevation)
            # Partition edges may belong to more than one rank.
            shared = np.isfinite(eta[nodes])
            np.testing.assert_allclose(eta[nodes[shared]], elevation[shared], rtol=0, atol=1e-10)
            np.testing.assert_allclose(tracers[nodes[shared]], values[shared], rtol=1e-10, atol=1e-10)
            eta[nodes], tracers[nodes], dry[nodes] = elevation, values, dry_nodes
    assert np.isfinite(eta).all()
    return day, eta, tracers, dry


def record(folder, zones, area, step=None):
    if step:
        day, eta, tracers, dry = assembled(folder / "outputs", step, len(area))
    else:
        with Dataset(folder / "hotstart.nc") as ds:
            day, eta, tracers, dry = fields(ds)
    depth = np.loadtxt(folder / "hgrid.gr3", skiprows=2, max_rows=len(area), usecols=3)
    inside = (zones > 0) & (depth + eta > 0)  # same non-negative column volume as posproceso.py
    weights = (depth[inside] + eta[inside]) * area[inside]
    c, moment = tracers[inside, :, 0], tracers[inside, :, 1] / 86400
    assert np.isfinite(tracers).all() and (weights > 0).all()
    age = moment / np.maximum(c, 1.e-5)
    def mean(field):
        return np.average(field.mean(axis=1), weights=weights)
    with np.load(folder / "resumen.npz") as z:
        idx, = np.flatnonzero(np.isclose(z["dias"], day, rtol=0, atol=1e-5))
        ref = float(z["serie_bahia"][idx])
    # Hypothetical age assigning elapsed time to the unlabelled fraction.
    # This is an accounting check at one instant, not a reconstruction of prior ages.
    wet = dry[inside] == 0
    wet_mean = np.average(c[wet].mean(axis=1), weights=weights[wet])
    return [folder.parent.name, folder.name, day, mean(c), c.min(), c.max(), mean(age), ref,
            mean(moment + day * (1 - c)), int((~wet).sum()), wet_mean, c[wet].min()]


def cases():
    for family, ids in (("robustez", [0, 5]), ("mecanismo", range(3)),
                        ("conjunto", range(704)), ("conjunto_calor", range(64))):
        for i in ids:
            folder = Path("runs", family, f"m{i:04d}")
            yield folder, None
            if family == "mecanismo" or (family == "robustez" and i == 0):
                yield folder, 315360 if family == "mecanismo" else 103680


if __name__ == "__main__":
    with np.load("datos/conjunto/posproceso_malla.npz") as mesh:
        zone, area = mesh["zona"], mesh["area"]
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["family", "member", "day", "mean_C", "min_C", "max_C", "age_d",
                     "archived_age_d", "initial_age_zero_d", "dry_positive_depth", "wet_mean_C", "wet_min_C"])
    for case, step in cases():
        writer.writerow(record(case, zone, area, step))
