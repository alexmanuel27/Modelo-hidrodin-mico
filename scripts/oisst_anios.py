"""Reconstruct the archived OISST input for the nine 2017–2025 central pairs."""
import csv
from collections import defaultdict
from datetime import date, timedelta
from math import isfinite
from pathlib import Path

SST = Path(__file__).resolve().parents[1] / "datos/forzamiento/sst"
NAME = "oisst_habana_2017_2025.csv"
LOG = "oisst_huecos_rellenados.txt"
DAY = timedelta(days=1)
YEARS = range(2017, 2026)


def daily_means(folder):
    observed = {}
    for year in YEARS:
        cells = defaultdict(list)
        with (folder / f"oisst_caja_{year}.csv").open(newline="") as stream:
            rows = csv.reader(stream)
            if next(rows) != ["time", "zlev", "latitude", "longitude", "sst"]:
                raise ValueError(f"Unexpected OISST columns for {year}")
            next(rows)  # ERDDAP units
            for stamp, _, _, _, raw in rows:
                if raw and isfinite(float(raw)):
                    cells[date.fromisoformat(stamp[:10])].append(float(raw))
        for day, samples in cells.items():
            # The original interpolation used the archived daily means at 0.001 °C.
            value = (round(sum(samples) / len(samples), 3), len(samples))
            if day in observed and observed[day] != value:
                raise ValueError(f"Inconsistent OISST downloads on {day}")
            observed[day] = value
    return observed


def reconstruct(folder):
    observed = daily_means(folder)
    first, last = date(2016, 12, 31), date(2025, 12, 31)
    days = [first + i * DAY for i in range((last - first).days + 1)]
    series = dict(observed)
    filled, skipped = [], []
    for day in days:
        if day in observed:
            continue
        if day - DAY in observed and day + DAY in observed:
            left, right = observed[day - DAY][0], observed[day + DAY][0]
            series[day] = ((left + right) / 2, 0)
            filled.append(f"{day}, {left:.3f}, {right:.3f}, {series[day][0]:.3f}")
        elif skipped and skipped[-1][1] == day - DAY:
            skipped[-1][1] = day
        else:
            skipped.append([day, day])
    # Each TEM_1.th must cover day 0 to day 120 without gaps. Never bridge longer gaps.
    for year in YEARS:
        for i in range(121):
            day = date(year, 1, 1) + i * DAY
            if day not in series:
                raise ValueError(f"Missing OISST on {day} in a simulation window")
    missing = sum((end - start).days + 1 for start, end in skipped)
    lines = [
        f"Huecos de un dia de {NAME} rellenados por interpolacion lineal (celdas = 0 marca la fila); "
        f"{len(filled) + missing} dias faltaban ({len(filled)} rellenados, {missing} no) "
        "en la descarga de ERDDAP (ncdcOisst21Agg).",
        "fecha, dia anterior, dia posterior, valor interpolado",
        *filled,
    ]
    for start, end in skipped:
        lines.append(f"Sin rellenar (hueco de {(end - start).days + 1} dias, {start} a {end}, "
                     "fuera de toda ventana de 120 d): no afecta a ninguna corrida.")
    with (folder / NAME).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["fecha", "sst_C", "celdas"])
        for day in days:
            if day in series:
                value, count = series[day]
                writer.writerow([day, f"{value:.3f}", count])
    (folder / LOG).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OISST 2017–2025: {len(filled)} single-day gaps filled, {missing} days outside runs left missing")


if __name__ == "__main__":
    reconstruct(SST)
