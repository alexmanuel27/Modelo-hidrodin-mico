"""V5. Aggregate the archived simulations, including the exploratory restart, pair and survey checks."""
import csv
import json
from pathlib import Path

import numpy as np

from analisis_conjunto import ZONAS
from anios import pares_anuales
from dos2002 import s_fases, s_obs
from salinidad_superficie import celdas, s11_dir
from inversa2002 import CASOS, Q_2016, q_medio
from jica_compara_modelo import analiza_miembro, observado, N_MIN_FASE
from jica_extrae_estaciones import fases
from landsat_termico import _modelo

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "resultados"


def table(name, header, rows):
    with (OUT / name).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def member(group, i):
    return ROOT / "runs" / group / f"m{i:04d}"


def summary(group, i):
    return json.loads((member(group, i) / "resumen.json").read_text())


def window_checks():
    # Order is identical in A and its thermal rerun. Use the actual timestamps.
    with (ROOT / "datos/conjunto/diseno.csv").open(newline="") as stream:
        ids = [int(row["miembro"]) for row in csv.DictReader(stream) if row["bloque"] == "A"]
    if ids != list(range(64)):
        raise ValueError("Expected 64 consecutive block A members")
    groups = ("conjunto", "conjunto_calor")
    series, primary = [], []
    for group in groups:
        cases = []
        for i in ids:
            with np.load(member(group, i) / "resumen.npz") as z:
                np.testing.assert_allclose(z["dias"], np.arange(1, 721) / 6, atol=1e-5, rtol=0)
                cases.append([z["serie_" + zone] for zone in ZONAS])
        series.append(cases)
        primary.append([summary(group, i)["edad_media_d_bahia"] for i in ids])
    # Conditions x members x zones x four-hourly outputs.
    data = np.asarray(series, dtype=float)
    if not np.isfinite(data).all():
        raise ValueError("Incomplete series")
    rows = []
    for start in (30, 60, 90):
        x, y = data[:, :, :, start*6:(start+30)*6].mean(axis=-1)
        ages = dict(zip(ZONAS, y.T))
        a, b = ages["canal"], ages["cuenca"]
        g, t = ages["Guasabacoa"], ages["Atares"]
        base = x[:, ZONAS.index("bahia")]
        delta = ages["bahia"] - base
        width = np.ptp(np.percentile(base, [5, 95]))
        rows.append([start+1, start+30, len(ids), width, np.median(delta), sum(delta > 0),
                     sum((a < b) & (b < g) & (g < t)), sum((b < g) & (b < t)),
                     sum(x[:, ZONAS.index("Atares")] > x[:, ZONAS.index("canal")]), sum(t > a),
                     sum(base > 14), sum(ages["bahia"] > 14)])
    table("table_S5.csv", ["first_day", "last_day", "pairs", "baseline_P95_minus_P5_d",
          "median_paired_change_d", "increases", "thermal_C1", "thermal_C4",
          "control_C2", "thermal_C2", "control_over_14", "thermal_over_14"], rows)
    for group, last in zip(groups, (x, y)):
        for i in ids:
            r = summary(group, i)
            vals = dict(zip(ZONAS, last[i]))
            assert (r["edad_media_d_Atares"] > r["edad_media_d_canal"]) == (vals["Atares"] > vals["canal"])
            assert (r["edad_media_d_bahia"] > 14) == (vals["bahia"] > 14)
    primary_delta = np.subtract(primary[1], primary[0])
    np.testing.assert_allclose([np.median(primary_delta), np.ptp(np.percentile(primary[0], [5, 95]))],
                               [5.40, 5.25], atol=.005, rtol=0)
    if not np.all(primary_delta > 0):
        raise ValueError("Check sign of primary differences")
    error = np.max(np.abs(primary_delta - delta))
    print("Table S5", rows, "Max difference from primary change (d)", error)
    np.testing.assert_allclose(np.array(rows)[:, 3:5], [[4.34, 3.79], [4.72, 6.98], [5.25, 5.40]],
                               atol=0.005, rtol=0)
    np.testing.assert_array_equal(np.array(rows)[:, 5:8], [[58, 62, 62], [64, 54, 54], [64, 58, 58]])
    np.testing.assert_array_equal(np.array(rows)[:, 8:], [[64, 64, 0, k] for k in (7, 40, 27)])
    np.testing.assert_allclose(primary_delta, delta, atol=0.003, rtol=0)


# Age ranks refer to the five distinct zones. The whole bay is an aggregate.
SPATIAL_ZONES = ("canal", "cuenca", "Marimelena", "Guasabacoa", "Atares")
ZONE_FIELDS = ["channel_d", "main_basin_d", "marimelena_d", "guasabacoa_d", "atares_d"]


def zone_ages(r, days):
    if r["dias"] != days or r["nan"]:
        raise ValueError("Incomplete simulation")
    return np.array([r["edad_media_d_" + zone] for zone in SPATIAL_ZONES])


def ranking(ages):
    if not np.isfinite(ages).all() or np.sum(ages == np.max(ages)) != 1:
        raise ValueError("Missing or tied maximum among zones")
    c, b, m, g, a = ages
    return [SPATIAL_ZONES[np.argmax(ages)], int(c < b < g < a), int(a > c), int(min(g, a) > b)]


def spatial_pairs():
    """Exploratory rankings in the primary window, 2016. Only A has thermal pairs."""
    with (ROOT / "datos/conjunto/diseno.csv").open(newline="") as stream:
        design = [(int(r["miembro"]), r["bloque"]) for r in csv.DictReader(stream)
                  if r["bloque"] in ("A", "B")]
    ids = [i for i, block in design if block == "A"]
    if len(set(i for i, _ in design)) != 128 or len(design) != 128 or ids != list(range(64)):
        raise ValueError("Check A+B membership before pairing")
    base = {i: zone_ages(summary("conjunto", i), 120) for i, _ in design}
    heat = {i: zone_ages(summary("conjunto_calor", i), 120) for i in ids}
    rows = []
    for family, members in (("base_AB", list(base.values())), ("control_A", [base[i] for i in ids]),
                            ("thermal_A", list(heat.values()))):
        x = np.asarray(members)
        top = [ranking(ages)[0] for ages in x]
        gap = x[:, 4] - x[:, 0]
        rows.append([family, len(x), top.count("Atares"), top.count("Marimelena"),
                     int(sum(gap > 0)), *np.percentile(gap, [5, 50, 95])])
    np.testing.assert_array_equal([r[1:5] for r in rows], [[128,123,5,128], [64,62,2,64], [64,49,15,64]])
    np.testing.assert_allclose([r[5:] for r in rows], [[4.1,5.8,8.3], [4.1,5.8,8.3], [4.9,7.3,10.8]],
                               rtol=0, atol=.05)
    table("spatial_summary_v5.csv", ["sample", "n", "oldest_atares", "oldest_marimelena",
          "atares_older_than_channel", "gap_p05_d", "gap_median_d", "gap_p95_d"], rows)
    pairs = []
    for i in ids:
        x, y = base[i], heat[i]
        a, b = x[4]-x[0], y[4]-y[0]
        pairs.append([i, ranking(x)[0], ranking(y)[0], a, b, b-a, *x, *y])
    transitions = [(r[1], r[2]) for r in pairs]
    np.testing.assert_array_equal([transitions.count((s, t)) for s in ("Atares", "Marimelena")
                                   for t in ("Atares", "Marimelena")], [49,13,0,2])
    changes = np.array([r[5] for r in pairs])
    np.testing.assert_equal(int(sum(changes > 0)), 64)
    np.testing.assert_allclose(np.median(changes), 1.49, rtol=0, atol=.005)
    table("spatial_pairs_v5.csv", ["member", "control_oldest", "thermal_oldest", "control_gap_d",
          "thermal_gap_d", "change_in_gap_d"] + [p+k for p in ("control_", "thermal_") for k in ZONE_FIELDS], pairs)

    paired_diagnostics(ids, base, heat)


def paired_diagnostics(ids, base, heat):
    """Exploratory checks. Screen full runs, then compare the same 30-day ages."""
    speeds, ages = [], []
    for group in ("conjunto", "conjunto_calor"):
        records = [summary(group, i) for i in ids]
        speeds.append([r["vmax_bahia"] for r in records])
        ages.append([r["edad_media_d_bahia"] for r in records])
    if not np.isfinite([speeds, ages]).all() or np.min(speeds) < 0:
        raise ValueError("Invalid in-bay maximum speed or whole-bay age")
    limit = 3.0
    vc, vt = np.asarray(speeds)
    keep = (vc <= limit) & (vt <= limit)
    control, thermal = np.asarray(ages)
    x, y = (np.array([runs[i] for i in ids]) for runs in (base, heat))
    control_gap, thermal_gap = x[:, 4] - x[:, 0], y[:, 4] - y[:, 0]
    switches = np.array([ranking(a)[0] == "Atares" and ranking(b)[0] == "Marimelena"
                         for a, b in zip(x, y)])
    np.testing.assert_array_equal([(vc > limit).sum(), (vt > limit).sum(), keep.sum()], [4, 10, 54])
    table("speed_pairs_v5.csv", ["member", "control_vmax_bay_m_s", "thermal_vmax_bay_m_s",
          "retained", "control_bay_d", "thermal_bay_d", "control_atares_minus_channel_d",
          "thermal_atares_minus_channel_d", "atares_to_marimelena"],
          zip(ids, vc, vt, keep.astype(int), control, thermal, control_gap, thermal_gap,
              switches.astype(int)))
    rows = []
    for label, mask in (("all", np.ones_like(keep)), ("both_at_most_3_m_s", keep)):
        a, b = control[mask], thermal[mask]
        rows.append([label, len(a), sum(b > a), np.median(b - a), np.ptp(np.percentile(a, [5, 95])),
                     sum(control_gap[mask] > 0), sum(thermal_gap[mask] > 0), sum(switches[mask]),
                     sum(a > 14), sum(b > 14)])
    np.testing.assert_allclose([r[1:] for r in rows], [[64,64,5.40,5.25,64,64,13,0,27],
                               [54,54,5.67,5.24,54,54,9,0,25]], atol=.005, rtol=0)
    table("speed_summary_v5.csv", ["subset", "n", "increases", "median_change_d",
          "control_p95_minus_p5_d", "control_C2", "thermal_C2", "atares_to_marimelena",
          "control_over_14", "thermal_over_14"], rows)

    # Report the lead in the thermal run, not the within-pair change in the lead.
    lead = (y[:, 2] - y[:, 4])[switches]
    np.testing.assert_array_equal([len(lead), sum(lead < .5)], [13, 8])
    np.testing.assert_allclose(np.percentile(lead, [0, 50, 100]), [.14, .45, 1.51], atol=.005, rtol=0)
    table("marimelena_switches_v5.csv", ["member", "thermal_marimelena_d", "thermal_atares_d",
          "thermal_lead_d", "under_12_h"], zip(np.asarray(ids)[switches], y[switches, 2],
          y[switches, 4], lead, (lead < .5).astype(int)))


def interannual_windows(annual):
    """Nested windows ending on day 120. Count runs for C2 and pairs for changes."""
    detail, summary_rows = [], []
    for length in (10, 20, 30, 40):
        count_c2 = increases = wider = switches = 0
        for year, (control, thermal) in annual.items():
            # Six equally spaced volume-weighted records per day, excluding the left endpoint.
            a, b = [v[:, -6*length:].mean(axis=1) for v in (control, thermal)]
            ca, cb = ranking(a[:-1])[0], ranking(b[:-1])[0]
            ga, gb = a[4]-a[0], b[4]-b[0]
            count_c2 += int(ga > 0) + int(gb > 0)
            increases += int(b[-1] > a[-1])
            wider += int(gb > ga)
            switches += int(ca != cb)
            detail.append([length, year, a[-1], b[-1], b[-1]-a[-1], ga, gb, gb-ga, ca, cb,
                           *a[:-1], *b[:-1]])
        summary_rows.append([length, 2*len(annual), count_c2, len(annual), increases, wider, switches])
    np.testing.assert_array_equal(summary_rows, [
        [10, 20, 20, 10, 8, 8, 2], [20, 20, 20, 10, 9, 9, 2],
        [30, 20, 20, 10, 10, 10, 3], [40, 20, 20, 10, 10, 10, 4]])
    table("interannual_windows_v5.csv",
          ["last_days", "year", "control_bay_d", "thermal_bay_d", "change_bay_d",
           "control_atares_minus_channel_d", "thermal_atares_minus_channel_d", "change_gap_d",
           "control_oldest", "thermal_oldest"]
          + [prefix + field for prefix in ("control_", "thermal_") for field in ZONE_FIELDS], detail)
    table("interannual_window_counts_v5.csv",
          ["last_days", "runs", "runs_atares_older_than_channel", "pairs", "bay_increases",
           "gap_increases", "oldest_zone_changes"], summary_rows)


def interannual_check():
    """One central pair per year. X4 tested bay means, the zonal comparisons are exploratory."""
    rows, annual = [], {}
    for year, (hot, cold) in pares_anuales().items():
        annual[year] = []
        cases = []
        for source in (cold, hot):
            folder = ROOT / "runs" / source
            record = json.loads((folder / "resumen.json").read_text())
            primary = zone_ages(record, 120)
            leader = ranking(primary)[0]
            gap = primary[4] - primary[0]
            # Cross-check the primary fields against time means of the four-hourly series.
            with np.load(folder / "resumen.npz") as data:
                t = data["dias"]
                np.testing.assert_allclose(t, np.arange(1, 721) / 6, atol=1e-5, rtol=0)
                values = np.stack([data["serie_" + zone] for zone in (*SPATIAL_ZONES, "bahia")]).astype(float)
                if values.shape != (6, 720) or not np.isfinite(values).all():
                    raise ValueError(f"Incomplete four-hourly data for {year}, {source}")
                annual[year].append(values)
                series = values[:-1, t > 90].mean(axis=1)
            if ranking(series)[0] != leader or not (gap > 0 and series[4] > series[0]):
                raise ValueError(f"Check zonal ranking for {year}, {source}")
            cases.append((record["edad_media_d_bahia"], leader, gap, series[4] - series[0], primary))
        a, b = cases
        if not (b[0] > a[0] and b[2] > a[2] and b[3] > a[3]):
            raise ValueError(f"Check bay-mean age and Atarés minus channel in {year}")
        rows.append([year, cold, hot, a[0], b[0], b[0]-a[0], a[1], b[1], a[2], b[2],
                     b[2]-a[2], *a[4], *b[4]])
    np.testing.assert_array_equal([r[0] for r in rows], np.arange(2016, 2026))
    interannual_windows(annual)
    np.testing.assert_array_equal([r[0] for r in rows if r[6] == "Marimelena"], [2020])
    np.testing.assert_array_equal([r[0] for r in rows if r[7] == "Marimelena"], [2018, 2019, 2020, 2023])
    np.testing.assert_array_equal([r[0] for r in rows if r[6] != r[7]], [2018, 2019, 2023])
    change = np.array([r[5] for r in rows])
    np.testing.assert_allclose([change.min(), change.max(), change.mean(), np.ptp(change)],
                               [.96, 6.07, 3.29, 5.11], atol=.005, rtol=0)
    table("interannual_v5.csv", ["year", "control_source", "thermal_source", "control_bay_d",
          "thermal_bay_d", "change_bay_d", "control_oldest", "thermal_oldest",
          "control_atares_minus_channel_d", "thermal_atares_minus_channel_d", "change_gap_d"]
          + [prefix + field for prefix in ("control_", "thermal_") for field in ZONE_FIELDS], rows)


def salinity_references():
    """Section 4.4 and Text S5. Keep the two numerators and the reference gap explicit."""
    with (OUT / "jica_sal_superficie_704.csv").open() as stream:
        samples = [(float(r["S_creciente_nodo"]) + float(r["S_bajamar_nodo"])) / 2
                   for r in csv.DictReader(stream)]
    median = float(np.median(samples))
    survey = s_obs(observado(), "2002-12")
    cells = celdas()
    variants = [s11_dir(member("salinidad", i), cells) for i in range(4)]
    rows = []

    def add(year, case, value, reference, denominator_start):
        gap = denominator_start - survey
        rows.append([year, case, value, reference, denominator_start, survey, gap,
                     100 * (reference - value) / gap])

    for case, value in zip(("bottom", "surface", "column", "surface_x1.7"), variants):
        add(2016, case, value, variants[0], median)
    for i, case in enumerate(("rivers", "rivers_drains", "rivers_drains_runoff")):
        with np.load(member("dos2002", i) / "jica_2002_dic.npz") as data:
            value = np.mean(s_fases(data))
        add(2002, case, value, median, median)
        if case == "rivers_drains_runoff":
            add(2002, "runoff_vs_surface_2016", value, variants[1], variants[1])
    np.testing.assert_allclose([median, survey, variants[0], variants[1]],
                               [35.370, 31.25, 35.215, 35.092], atol=.0005, rtol=0)
    np.testing.assert_array_equal(np.rint([r[-1] for r in rows]), [0, 3, 18, 17, 9, 18, 28, 22])
    table("salinity_references_v5.csv", ["year", "case", "S11", "numerator_reference",
          "gap_reference", "survey_S11", "gap", "percent_of_gap"], rows)


def drains_check():
    """Compare final 30-day fields and four-hourly series in all six 2002 inflow tests."""
    rows, windows = [], []
    cases = [("dos2002", 0, "rivers"), ("dos2002", 1, "rivers_drains"),
             ("dos2002", 2, "rivers_drains_runoff")]
    cases.extend(("inversa2002", i, f"rivers_drains_x{k}_fixed_runoff") for i, k in enumerate((2, 4, 8)))
    for group, i, forcing in cases:
        r = summary(group, i)
        primary = zone_ages(r, 122)
        trend = r["deriva_edad_bahia_d_por_d"]
        with np.load(member(group, i) / "resumen.npz") as data:
            t = data["dias"]
            np.testing.assert_allclose(t, np.arange(1, 733)/6, atol=1e-5, rtol=0)
            series = np.array([data["serie_" + zone] for zone in SPATIAL_ZONES], float)
            slope = np.polyfit(t[-60:], data["serie_bahia"][-60:], 1)[0]
            np.testing.assert_allclose(slope, trend, atol=1e-5, rtol=0)
        for width in (10, 20, 30, 40):
            ages = series[:, -6*width:].mean(axis=1)
            windows.append([group, i, forcing, 123-width, 122, width, *ages, ages[4]-ages[0],
                            ages[2]-ages[4], *ranking(ages)])
            if width == 30:
                np.testing.assert_allclose(ages, primary, atol=.002, rtol=0)
                np.testing.assert_array_equal(ranking(ages), ranking(primary))
                gap = ages[4] - ages[0]
        c, b, m, g, a = primary
        rows.append([i, forcing, 93, 122, c, a, a-c, gap, group, b, m, g, trend, *ranking(primary)])
    np.testing.assert_allclose([r[6] for r in rows], [6.65, 3.84, 3.23, 2.02, 1.46, 1.33], atol=.005, rtol=0)
    np.testing.assert_allclose([r[7] for r in rows], [r[6] for r in rows], atol=.001, rtol=0)
    np.testing.assert_array_equal([r[-3:] for r in rows], [[1,1,1], [0,1,1]] + [[0,1,0]]*4)
    np.testing.assert_array_equal([r[-4] for r in rows], ["Marimelena"]*6)
    np.testing.assert_array_equal([r[-4] for r in windows], ["Atares", "Atares", "Marimelena", "Atares"]
                                  + ["Marimelena"]*20)
    np.testing.assert_array_equal([r[-2] for r in windows], [1]*24)
    np.testing.assert_allclose([windows[1][-5], windows[2][-5]], [-.23, .38], atol=.005, rtol=0)
    np.testing.assert_allclose([r[12] for r in rows], [.48,.43,.16,.26,.17,.11], atol=.005, rtol=0)
    flags = ["oldest", "C1", "C2", "C4"]
    table("drains_2002_v5.csv", ["member", "inflows", "first_day", "last_day", "channel_d",
          "atares_d", "atares_minus_channel_d", "difference_from_4h_series_d", "family", "main_basin_d",
          "marimelena_d", "guasabacoa_d", "bay_trend_d_per_d"] + flags, rows)
    table("windows_2002_v5.csv", ["family", "member", "inflows", "first_day", "last_day", "width_d"]
          + ZONE_FIELDS + ["atares_minus_channel_d", "marimelena_minus_atares_d"] + flags, windows)



def salinity_checks():
    rows = []
    for k, case in CASOS:
        with np.load(case / "jica_2002_dic.npz") as z:
            q = q_medio(case)
            rows.append([k, q, q / Q_2016, np.mean(s_fases(z)), analiza_miembro(z)["b_n"]["media"]])
    table("table_5.csv", ["factor", "total_m3_s", "times_rivers", "S11", "deep_minus_surface"], rows)
    np.testing.assert_allclose(np.array(rows)[:, [1, 3, 4]],
                               [[4.71, 34.23, .99], [8.35, 33.16, 2.02], [15.63, 32.44, 2.65],
                                [30.19, 31.84, 3.01]], atol=.005, rtol=0)
    # S5 uses the same fixed set of stations in both phases, even if a shallower
    # station has valid 5 m samples at high water. JICA reports network means only.
    with np.load(dict(CASOS)[8] / "jica_2002_dic.npz") as z:
        levels = list(z["niveles"])
        s = z["S_n"].astype(float)
        d = s[:, :, levels.index("m5")] - s[:, :, levels.index("sup")]
        keep = np.isfinite(d).all(axis=0)
        stations = " ".join(map(str, z["estaciones"][keep]))
        masks = fases(z["t"], z["eta_bay"])
    obs = observado()
    rows = []
    for label, phase, mask in zip(("flood", "low water"), ("creciente", "bajamar"), masks):
        if mask.sum() < N_MIN_FASE or keep.sum() != 9:
            raise ValueError("Unexpected coverage for the 5 m comparison")
        reference = obs["2002-12", phase, "5"][0] - obs["2002-12", phase, "superficie"][0]
        rows.append([label, stations, mask.sum(), d[mask][:, keep].mean(), reference])
    table("text_S5.csv", ["phase", "model_stations", "times", "model_5m_minus_surface",
                           "survey_difference_of_means"], rows)
    np.testing.assert_allclose([r[-2:] for r in rows], [[1.46, 3.5], [1.42, 5.2]], atol=.005, rtol=0)
    print("S5", rows)


def central_runs():
    with np.load(ROOT / "datos/conjunto/posproceso_malla.npz") as m:
        channel = m["zona"] == 1
        weights = m["area"][channel]
    rows = []
    for i in (0, 2, 3, 4, 1, 5):  # Table S4, from left to right
        r = summary("robustez", i)
        with np.load(member("robustez", i) / "resumen.npz") as z:
            levels = [np.average(z[key][channel], weights=weights) for key in ("edad_sup", "edad_fondo")]
        rows.append([i, *(r["edad_media_d_" + k] for k in ZONAS), r["deriva_edad_bahia_d_por_d"], *levels])
    table("table_S4.csv", ["member", *ZONAS, "trend_d_per_day", "channel_surface", "channel_bottom"], rows)
    np.testing.assert_allclose([row[6] for row in rows], [6.6, 6.9, 7.5, 6.6, 16.8, 11.2], atol=.05, rtol=0)
    with np.load(member("mecanismo", 0) / "resumen.npz") as tide:
        t, age = tide["dias"], tide["serie_bahia"].astype(float)
        windows = [[end-29, end, age[(t > end-30) & (t <= end)].mean()] for end in (120, 365)]
    table("tide_only.csv", ["first_day", "last_day", "bay_age_d"], windows)
    np.testing.assert_allclose([r[2] for r in windows], [49.4, 166.2], atol=.05, rtol=0)
    drift = summary("mecanismo", 1)["deriva_edad_bahia_d_por_d"]
    print("Tide + wind drift (d/d)", drift)
    np.testing.assert_allclose(drift, .093, atol=.0005, rtol=0)
    with (OUT / "jica_sal_superficie_704.csv").open(newline="") as stream:
        sal = [(float(r["S_creciente_nodo"]) + float(r["S_bajamar_nodo"])) / 2
               for r in csv.DictReader(stream)]
    if len(sal) != 704 or not np.all(np.array(sal) > 31.25):
        raise ValueError("Unexpected ensemble salinity")
    np.testing.assert_allclose(np.percentile(sal, [5, 50, 95]), [34.94, 35.37, 35.68], atol=.005, rtol=0)
    np.testing.assert_allclose(_modelo()["fria"], -2.54, atol=.005, rtol=0)


def restart_checks():
    """Summarise the original restarts as snapshots, without pooling different days."""
    with (OUT / "age_restarts_v5.csv").open(newline="") as stream:
        raw = list(csv.DictReader(stream))
    data = {(r["family"], int(r["member"][1:]), int(float(r["day"]))): r for r in raw}
    if len(data) != len(raw) or len(raw) != 777:
        raise ValueError("Unexpected checkpoint count or duplicate checkpoint")
    def field(rows, key):
        return np.array([float(r[key]) for r in rows])
    err = np.abs(field(raw, "age_d") - field(raw, "archived_age_d"))
    if not (np.all(err < .026) and np.all(field(raw, "min_C") > 1e-5)
            and np.all(field(raw, "max_C") < 1.000001)):
        raise ValueError("Check restart and archived fields")
    np.testing.assert_allclose(field(raw, "wet_mean_C"), field(raw, "mean_C"), atol=2e-6, rtol=0)
    rows = []
    for family, n, day, expected in (("conjunto", 704, 60, 72), ("conjunto", 704, 100, 632),
                                     ("conjunto", 128, 60, 26), ("conjunto", 128, 100, 102),
                                     ("conjunto_calor", 64, 100, 64)):
        group = [data[family, i, day] for i in range(n) if (family, i, day) in data]
        if len(group) != expected:
            raise ValueError("Unexpected number of records at this time")
        c = field(group, "mean_C")
        change = field(group, "initial_age_zero_d") - field(group, "age_d")
        rows.append([family, n, day, len(group), c.min(), np.median(c), np.median(change), change.max()])
    np.testing.assert_allclose(np.array([r[4] for r in rows]) * 100,
                               [96.41, 99.79, 98.01, 99.84, 99.38], atol=.005, rtol=0)
    np.testing.assert_allclose([r[-1] for r in rows], [1.634, .174, .929, .138, .521], atol=.0005, rtol=0)
    table("age_coverage_v5.csv", ["family", "design_n", "day", "records", "minimum_mean_C",
          "median_mean_C", "median_added_age_d", "maximum_added_age_d"], rows)
    checks = [("robustez", 0, 100), ("robustez", 5, 110), ("conjunto_calor", 29, 100),
              *(("mecanismo", i, 365) for i in range(3))]
    np.testing.assert_allclose([float(data[k]["mean_C"]) for k in checks],
                               [.99999733,.99963153,.99783698,.47104766,.96547887,1], atol=1e-7, rtol=0)
    np.testing.assert_allclose([float(data["mecanismo", 0, 365][key]) for key in ("age_d", "initial_age_zero_d")],
                               [169.1, 237.2], atol=.05, rtol=0)
    both = [i for i in range(64) if ("conjunto", i, 100) in data]
    for key in ("age_d", "initial_age_zero_d"):
        d = [float(data["conjunto_calor", i, 100][key]) - float(data["conjunto", i, 100][key]) for i in both]
        if len(d) != 47 or min(d) <= 0:
            raise ValueError("Check paired snapshot signs")
        print("Day 100, 47 matched restarts", key, np.median(d))
    print("Maximum snapshot difference from archived age (d)", err.max())
    return both


def paired_checks(both):
    from salinidad_superficie import celdas, s11_dir
    cells = celdas()
    rows = []
    for i in range(64):
        base, heat = (summary(g, i) for g in ("conjunto", "conjunto_calor"))
        sb, sh = (s11_dir(member(g, i), cells) for g in ("conjunto", "conjunto_calor"))
        rows.append([i, base["edad_media_d_bahia"], heat["edad_media_d_bahia"],
                     base["deriva_edad_bahia_d_por_d"], sb, sh])
    table("pairs_v5.csv", ["member", "base_d", "thermal_d", "base_drift", "base_S11", "thermal_S11"], rows)
    ids, a, b, trend, sb, sh = np.asarray(rows).T
    # Descriptive comparisons within the same 64 pairs. No interpretation as probabilities.
    p95, highest = np.percentile(a, [95, 100])
    counts = [[name, threshold, int((a>threshold).sum()), int((b>threshold).sum())]
              for name, threshold in [('week',7),('fortnight',14),('control_P95',p95),('control_max',highest)]]
    np.testing.assert_array_equal([r[2:] for r in counts], [[42,63],[0,27],[4,52],[0,40]])
    table("paired_thresholds_v5.csv", ["reference", "age_d", "control_above", "thermal_above"], counts)
    if not np.all((sh < sb) & (sh > 31.25)):
        raise ValueError("Check thermal salinities")
    np.testing.assert_allclose([np.median(sb), np.median(sh), sh.min(), np.median(sh-sb)],
                               [35.37, 35.18, 33.95, -.17], atol=.005, rtol=0)
    sets = (("all", ids >= 0), ("added", ids >= 16), ("stable_control", abs(trend) <= .05),
            ("both_day100", np.isin(ids, both)))
    rows = []
    for group, mask in sets:
        delta = (b-a)[mask]
        rows.append([group, len(delta), sum(delta > 0), np.median(delta), np.ptp(np.percentile(a[mask], [5, 95]))])
    np.testing.assert_allclose([r[1:] for r in rows], [[64,64,5.40,5.25], [48,48,5.40,5.34],
                               [59,59,5.38,5.39], [47,47,5.43,5.36]], atol=.005, rtol=0)
    table("paired_subsets_v5.csv", ["subset", "n", "increases", "median_change_d", "baseline_span_d"], rows)


def winter_check():
    with (ROOT / "datos/forzamiento/sst/oisst_habana.csv").open() as stream:
        sst = {r["fecha"]: float(r["sst_C"]) for r in csv.DictReader(stream)}
    with (member("termico", 0) / "termico_diario.csv").open() as stream:
        rows = []
        for r in csv.DictReader(stream):
            date = str(np.datetime64("2016-01-01") + int(r["dia"]) - 1)
            if int(date[5:7]) in (11, 12, 1, 2, 3):
                rows.append([date, float(r["T_bahia_sup"]) - sst[date]])
    temp = [r[1] for r in rows]
    np.testing.assert_allclose([len(rows), np.mean(temp), np.median(temp)], [151, -2.54, -2.77], atol=.005, rtol=0)
    table("winter_contrast_v5.csv", ["date", "model_bay_minus_OISST_C"], rows)


if __name__ == "__main__":
    paired_checks(restart_checks())
    winter_check()
    window_checks()
    spatial_pairs()
    interannual_check()
    salinity_references()
    drains_check()
    salinity_checks()
    central_runs()
