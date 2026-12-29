"""Draw Fig. 1, Figs. S1 and S6 and the V5 graphical abstract."""
from pathlib import Path
import numpy as np
from matplotlib.lines import Line2D
import csv
out = Path(__file__).resolve().parents[1] / "docs" / "figuras" / "articulo"
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Polygon, FancyBboxPatch

plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.linewidth": 0.6})
SEA, RIV, HEAT, GREY, INK = "#2b6cb0", "#d97706", "#b91c1c", "#9ca3af", "#1f2937"

fig = plt.figure(figsize=(7.2, 3.8))
ax1 = fig.add_axes([0.005, 0.10, 0.42, 0.78])

# (a) along-channel section: a two-layer (estuarine) circulation, sea on the left, bay on the right
ax1.set_xlim(0, 10); ax1.set_ylim(-4.0, 2.3); ax1.axis("off")
bed = [(0, -3.3), (6.2, -3.0), (8.6, -2.5), (10, -1.2)]
surf_y = 0.0
iface = [(0, -1.15), (10, -0.85)]                       # interface between the two layers
ax1.add_patch(Polygon([(0, surf_y), (10, surf_y), iface[1], iface[0]], closed=True,
                      fc="#fde68a", ec="none"))           # upper layer: river-diluted water
ax1.add_patch(Polygon([iface[0], iface[1]] + bed[::-1], closed=True, fc="#dbeafe", ec="none"))
ax1.add_patch(Polygon(bed + [(10, -4.0), (0, -4.0)], closed=True, fc="#d6d3d1", ec="none"))
ax1.plot([0, 10], [surf_y, surf_y], color=INK, lw=0.6)
ax1.plot(*zip(*iface), color=INK, lw=0.5, ls=(0, (4, 3)))
# region names on the surface
ax1.text(0.6, 0.15, "SEA", color=SEA, fontsize=7.5, fontweight="bold", ha="center")
ax1.text(3.2, 0.15, "entrance channel (1.5 km)", color=INK, fontsize=6.5, ha="center")
ax1.text(8.6, 0.15, "BAY", color=INK, fontsize=7.5, fontweight="bold", ha="center")
# upper layer flows out, lower layer flows in, and the loop closes inside the bay
ax1.add_patch(FancyArrowPatch((9.0, -0.5), (0.3, -0.62), arrowstyle="-|>", mutation_scale=12,
                              color=RIV, lw=2.2))
ax1.text(4.6, -0.33, "out: river-diluted water near the surface", color="#92400e", fontsize=6.3,
         ha="center", va="bottom")
ax1.add_patch(FancyArrowPatch((0.3, -2.45), (7.7, -2.05), arrowstyle="-|>", mutation_scale=12,
                              color=SEA, lw=2.2))
ax1.text(3.9, -2.55, "in: sea water near the bottom", color=SEA, fontsize=6.3, ha="center",
         va="top", rotation=3)
ax1.add_patch(FancyArrowPatch((8.0, -1.95), (9.0, -0.62), connectionstyle="arc3,rad=0.45",
                              arrowstyle="-|>", mutation_scale=10, color=INK, lw=1.0))
ax1.text(7.8, -1.50, "mixing", fontsize=6.3, color=INK, ha="center")
ax1.text(5.0, -3.6, "equivalent rate (volume / age) $\\approx$ 50 m$^3$ s$^{-1}$, 25 $\\times$ inflow",
         fontsize=6.3, ha="center", color=INK, style="italic")
# rivers enter at the head of the bay
ax1.annotate("", xy=(9.75, 0.02), xytext=(9.75, 1.25),
             arrowprops=dict(arrowstyle="-|>", color=RIV, lw=1.4))
ax1.text(10.0, 1.35, "rivers\n2 m$^3$ s$^{-1}$", ha="right", va="bottom", color=RIV, fontsize=6.5)
# air-sea heat flux, left out of the ensemble: in winter the bay loses heat through its surface
for x in (6.2, 6.8, 7.4):
    ax1.annotate("", xy=(x, 1.2), xytext=(x, 0.03),
                 arrowprops=dict(arrowstyle="-|>", color=HEAT, lw=1.3))
ax1.text(6.8, 1.35, "winter heat loss\n(thermal runs)", color=HEAT, fontsize=6.5,
         ha="center", va="bottom")
ax1.text(0.0, 2.3, "a", fontweight="bold", fontsize=10, va="top")

# Panel b. The same source table supplies the seven variants in Fig. S1.
with (out / "fig_jica_comparison_v2.csv").open(newline="") as stream:
    rows = list(csv.DictReader(stream))
ph2 = lambda pan: [float(r["valor"]) for r in rows if r["panel"] == pan and r["serie"].startswith("2016")]
y02 = lambda pan: [float(r["valor"]) for r in rows if r["panel"] == pan and r["serie"].startswith("2002")]
ens = [r for r in rows if r["panel"] == "a_S11" and r["serie"] == "704 miembros"][0]
OBS_DEP = {"superficie": 15.9, "5 m": 16.3, "10 m": 17.1}
ratio = lambda f: [v / OBS_DEP[d] for d in OBS_DEP for v in f("c_corriente_" + d)]
ls = {r["serie"] + "|" + r["variante"]: r for r in rows if r["panel"] == "d_landsat"}
specs = [
    ("Surface salinity, December 2002", "model saltier", (30.5, 36.3)),
    ("Vertical salinity contrast, bay", "model less stratified", (0, 6)),
    ("Channel speed, model \u00f7 observed", "model slower", (0, 1.15)),
    ("Bay \u2212 sea temperature, Nov\u2013Mar (\u00b0C)", "model colder", (-3.0, 1.6)),
]
H, GAP, TOP = 0.10, 0.115, 0.80
for k, (title, verdict, xl) in enumerate(specs):
    ax = fig.add_axes([0.53, TOP - k * (H + GAP) - H, 0.44, H])
    ax.set_xlim(*xl); ax.set_ylim(-0.9, 0.9); ax.set_yticks([])
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="x", labelsize=6.5, length=2, pad=1)
    ax.text(0, 1.08, title, transform=ax.transAxes, fontsize=6.8, color=INK, va="bottom")
    ax.text(1, 1.08, verdict, transform=ax.transAxes, fontsize=6.5, color=HEAT, va="bottom",
            ha="right", style="italic")
    if k == 0:
        ax.axvline(31.25, color="black", lw=1.4)
        ax.plot([float(ens["lo"]), float(ens["hi"])], [0.55, 0.55], color=GREY, lw=4, solid_capstyle="butt")
        ax.plot(float(ens["valor"]), 0.55, "|", color=INK, ms=7, mew=1.2)
        ax.plot(ph2("a_S11"), [0] * 4, "o", ms=4, color=SEA)
        ax.plot(y02("a_S11"), [-0.55] * 3, "^", ms=4.5, color=RIV)
    elif k == 1:
        ax.plot([3.7, 5.5], [0.55, 0.55], color="black", lw=4, solid_capstyle="butt")
        ax.text(4.6, 0.0, "observed range", fontsize=6, ha="center", va="center", color=INK)
        ax.plot(ph2("b_dS_nodo"), [0] * 4, "o", ms=4, color=SEA)
        ax.plot(y02("b_dS_nodo"), [-0.55] * 3, "^", ms=4.5, color=RIV)
    elif k == 2:
        ax.axvline(1.0, color="black", lw=1.4)
        ax.plot(ratio(ph2), [0] * 12, "o", ms=3.5, color=SEA, alpha=0.85)
        ax.plot(ratio(y02), [-0.55] * 9, "^", ms=4, color=RIV, alpha=0.85)
    else:
        for key, yy, col in (("interior > 200 m|nov-mar", 0.3, "black"), ("bahia completa|nov-mar", 0.75, GREY)):
            r = ls[key]; v, lo, hi = float(r["valor"]), float(r["lo"]), float(r["hi"])
            ax.errorbar(v, yy, xerr=[[v - lo], [hi - v]], fmt="s", ms=3.5, color=col, lw=1, capsize=2)
            ax.text(-0.15, yy, "Landsat, " + ("interior" if col == "black" else "whole bay"), fontsize=6,
                    ha="right", va="center", color=INK if col == GREY else col)
        ax.plot(float(ls["modelo con calor 2016|nov-mar"]["valor"]), -0.45, "D", ms=4.5, color=HEAT)
        ax.text(-2.35, -0.45, "heat flux + OISST", fontsize=6, va="center", color=HEAT)
        ax.axvline(0, color=INK, lw=0.5)
# legend for panel (b)
hand = [Line2D([], [], color="black", lw=1.4, label="observed"),
        Line2D([], [], color=GREY, lw=4, label="704 members, P5\u2013P95"),
        Line2D([], [], marker="o", ls="", color=SEA, ms=4, label="2016 variants"),
        Line2D([], [], marker="^", ls="", color=RIV, ms=4.5, label="2002 runs"),
        Line2D([], [], marker="D", ls="", color=HEAT, ms=4, label="heat flux + OISST")]
fig.legend(handles=hand, loc="upper left", bbox_to_anchor=(0.525, 1.0), ncol=3, fontsize=6.2,
           frameon=False, handlelength=1.6, columnspacing=1.0)
fig.text(0.475, 0.92, "b", fontweight="bold", fontsize=10, va="top")
fig.savefig(out / "fig_concept_v5.pdf")
plt.close(fig)

# Fig. S1
C16, C02, COBS, CENS, CCAL = SEA, RIV, INK, "#c7cdd6", HEAT
labels = ["Bottom injection (control)", "Surface injection", "Whole column", "Surface, 1.7 × discharge",
          "Three rivers", "+ drains", "+ drains + rainfall runoff"]
ens = [float(ens[k]) for k in ("lo","valor","hi")]
so, lo_b, hi_b = 31.25, 3.7, 5.5
series = lambda name: ph2(name) + y02(name)
speeds = np.array([series("c_corriente_" + depth) for depth in OBS_DEP]).T
colours = [C16] * 4 + [C02] * 3
plt.rcParams.update({"font.size": 7})
fig, ax = plt.subplots(2, 2, figsize=(7.48, 5.2), gridspec_kw={"hspace": 0.5, "wspace": 0.22})
ypos = [8, 7, 6, 5, 3, 2, 1]
a, b, c, d = ax.ravel()
a.axvline(so, color=COBS, lw=1)
a.plot(ens[::2], [9, 9], color="#888888", lw=3, solid_capstyle="butt")
a.plot(ens[1], 9, "o", color="#555555", ms=4)
a.scatter(series("a_S11"), ypos, c=colours, s=18)
a.set_yticks([9]+ypos, ["704 members (P5–P95)"]+labels)
a.set_xlabel("Mean surface salinity, 11 stations")
a.set_title("(a) Surface salinity", loc="left", fontsize=8)
a.set_ylim(-0.4, 9.8)
a.text(so+0.12, 0, "December 2002 mean  31.25", va="center", fontsize=6, color=COBS)
b.axvspan(lo_b, hi_b, color=COBS, alpha=0.15, lw=0)
b.scatter(series("b_dS_nodo"), ypos, c=colours, s=18)
b.axvline(lo_b/2, color=COBS, lw=0.8, ls=":")
b.text(lo_b/2+0.10, 0, "Threshold  1.85", va="center", fontsize=6, color=COBS)
b.set(yticks=[], ylim=a.get_ylim(), xlim=(0,6), xlabel="Vertical salinity contrast, station mean")
b.set_title("(b) Stratification", loc="left", fontsize=8)
b.text(4.6, 6, "Observed\n3.7–5.5", ha="center", fontsize=7)
xs = np.arange(3)
c.bar(xs, list(OBS_DEP.values()), width=0.62, color=CENS)
for k, (speed, colour) in enumerate(zip(speeds, colours)):
    c.plot(xs+(k-3)*0.07, speed, "o^"[k > 3], color=colour, ms=3.5)
c.set_yticks([0,5,10,15,20])
c.set(ylim=(0,20), ylabel="Speed at station 1 (cm/s)")
c.set_xticks(xs, ["Surface","5 m","10 m"])
c.set_title("(c) Channel currents", loc="left", fontsize=8)
c.legend(handles=hand[2:4], loc="upper center", ncol=2, frameon=False, fontsize=6)
xs = np.arange(2)
def temperatures(key):
    return [ls[key + "|" + season] for season in ("nov-mar","jun-sep")]

for off,key,col,label in [(-0.16,"bahia completa","#7F7F7F","Whole bay"), (0.16,"interior > 200 m",INK,"Interior > 200 m")]:
    v, lo, hi = [np.array([float(r[k]) for r in temperatures(key)]) for k in ("valor","lo","hi")]
    d.errorbar(xs+off, v, yerr=[v-lo,hi-v], fmt="s", color=col, ms=4, capsize=2, lw=0.8, label=f"Landsat, {label}")
d.plot(xs,[float(r["valor"]) for r in temperatures("modelo con calor 2016")],"D",color=CCAL,ms=4.5,label="Heat flux + OISST (2016)")
d.axhline(0,color=COBS,lw=0.5)
d.set_xticks(xs, ["Nov–Mar","Jun–Sep"])
d.set_ylabel("Bay − sea (°C)")
d.set_title("(d) Surface temperature",loc="left",fontsize=8)
d.legend(frameon=False, fontsize=5.8, loc="upper left")
for q in ax.ravel():
    q.spines[["top", "right"]].set_visible(False)
fig.savefig(out / "fig_jica_comparison_v5.pdf", bbox_inches="tight")
plt.close(fig)

# Graphical abstract
fig = plt.figure(figsize=(13 / 2.54, 5 / 2.54))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 13); ax.set_ylim(0, 5); ax.axis("off")

ax.text(6.5, 4.64, "Thermal forcing raises water age in all 64 paired runs", ha="center",
        fontsize=8.5, fontweight="bold", color=INK)
ax.text(8.55, 4.15, "Age of labelled water on days 91–120 in 2016",
        ha="center", va="center", fontsize=6.4, color=INK)

# 1. mechanism: two-layer exchange (schematic)
x0, y0, w, h = 0.25, 0.55, 3.6, 3.3
ax.add_patch(Polygon([(x0, y0 + h), (x0 + w, y0 + h), (x0 + w, y0 + h - 0.75), (x0, y0 + h - 0.95)],
                     closed=True, fc="#fde68a", ec="none"))
ax.add_patch(Polygon([(x0, y0 + h - 0.95), (x0 + w, y0 + h - 0.75), (x0 + w, y0 + 0.9), (x0, y0 + 0.35)],
                     closed=True, fc="#dbeafe", ec="none"))
ax.add_patch(Polygon([(x0, y0 + 0.35), (x0 + w, y0 + 0.9), (x0 + w, y0), (x0, y0)], closed=True,
                     fc="#d6d3d1", ec="none"))
ax.add_patch(FancyArrowPatch((x0 + w - 0.2, y0 + h - 0.4), (x0 + 0.15, y0 + h - 0.45), arrowstyle="-|>",
                             mutation_scale=8, color=RIV, lw=1.6))
ax.add_patch(FancyArrowPatch((x0 + 0.15, y0 + 1.0), (x0 + w - 0.5, y0 + 1.4), arrowstyle="-|>",
                             mutation_scale=8, color=SEA, lw=1.6))
ax.text(x0 + 0.1, y0 + h + 0.12, "sea", color=SEA, fontsize=6.5, fontweight="bold")
ax.text(x0 + w - 0.1, y0 + h + 0.12, "bay", color=INK, fontsize=6.5, fontweight="bold", ha="right")
ax.text(x0 + w / 2, y0 + h - 0.72, "fresher water out", color="#92400e", fontsize=6, ha="center")
ax.text(x0 + 0.98, y0 + 0.71, "seawater in", color=SEA, fontsize=6, ha="center")
ax.text(x0 + w / 2, y0 + 1.95, "Older water in Atarés\nthan in the channel\nin all 64 pairs", color=INK, fontsize=6.3,
        ha="center", va="center")

def box(x, y, w, h, title, lines, col):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.15",
                                fc="white", ec=col, lw=1.2))
    ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="top", fontsize=6.8, fontweight="bold",
            color=col)
    ax.text(x + w / 2, y + h - 0.90, lines, ha="center", va="top", fontsize=6.0, color=INK,
            linespacing=1.32)

box(4.35, 0.55, 3.75, 3.3, "704 simulations",
    "128 base runs\nMedian age  7.8 days\nP5–P95  5.6–10.4 days\n\nRiver discharge ranks first\namong nine inputs", SEA)
box(8.65, 0.55, 4.1, 3.3, "64 paired reruns",
    "Heat flux + OISST\nMedian increase  5.40 days\nControl P5–P95 width  5.25 days\n\nMean age above 14 days\n0/64 controls → 27/64 reruns", HEAT)
for xa, xb in ((3.9, 4.3), (8.15, 8.6)):
    ax.add_patch(FancyArrowPatch((xa, 2.2), (xb, 2.2), arrowstyle="-|>", mutation_scale=9, color=INK, lw=1.1))
fig.savefig(out / "graphical_abstract_v5.pdf")
fig.savefig(out / "graphical_abstract_v5.png", dpi=400)
plt.close(fig)

# Fig. S6. Repeat the original draws in their original order, then omit Q
# from the denominator with exactly the same return fractions.
import prisma_marea as pm
S, rise, rate, _ = pm.marea_diaria()
k = pm.RNG.integers(0, len(S), pm.N)
draws = {key: pm.muestrea(*limits) for key, limits in pm.ENTRADAS.items()}
mc = pm.calcula(S_m=S[k], Rmax_m=rise[k], W_ms=rate[k], **draws)
times = [mc["Tf_dias"], mc["Tr_dias"], mc["Tf_dias"]/(1-draws["beta"])]
fig, (a, b) = plt.subplots(1, 2, figsize=(7.48, 2.8), layout="constrained")
styles = [("Ideal tide", SEA, "-"), ("Return flow + rivers", "#bc4c12", "--"),
          ("Return flow only", "#007765", "-.")]
for values, (label, colour, style) in zip(times, styles):
    print(label, np.percentile(values, [5,50,95]))
    a.hist(np.minimum(values, 80), bins=np.arange(81), histtype="step",
           lw=1.1, color=colour, ls=style, label=f"{label}  {np.median(values):.1f} d")
    a.axvline(np.median(values), color=colour, ls=":", lw=0.8)
a.set(xlim=(0,80), xlabel="Flushing time (days)", ylabel="Samples")
a.legend(frameon=False, loc="upper right", fontsize=6.5)
b.hist(mc["excursion_m"], bins=60, color="#7b90a3")
b.axvline(pm.L_CANAL, color=INK, ls="--", lw=0.9)
b.text(pm.L_CANAL-30, .95, "Channel length\n1530 m", transform=b.get_xaxis_transform(),
       ha="right", va="top")
b.set(xlabel="Excursion during the largest daily flood (m)", ylabel="Samples")
for axis, title in zip([a,b], ["(a) Tidal prism","(b) Tidal excursion"]):
    axis.spines[["top","right"]].set_visible(False)
    axis.set_title(title, loc="left", fontsize=8)
    axis.yaxis.set_major_formatter("{x:,.0f}")
fig.savefig(out / "fig_prisma_v5.pdf")
plt.close(fig)
