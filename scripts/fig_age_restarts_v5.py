"""Plot V5 Fig. S16 from the retained AGE checkpoints."""
from pathlib import Path
import csv
import numpy as np
from estilo_figuras import plt, estilo, guarda, AZUL, BERMELLON, ANCHO2, MM

with (Path(__file__).resolve().parents[1] / "resultados/age_restarts_v5.csv").open(newline="") as src:
    data = {(r["family"], int(r["member"][1:]), int(float(r["day"]))): r for r in csv.DictReader(src)}


def ages(family, ids, day):
    return np.array([[float(data[family, i, day][key]) for i in ids]
                     for key in ("age_d", "initial_age_zero_d")])


pairs = [i for i in range(64) if ("conjunto", i, 100) in data]
delta = ages("conjunto_calor", pairs, 100) - ages("conjunto", pairs, 100)
assert len(pairs) == 47 and delta.min() > 0
x = np.arange(1, len(pairs) + 1)
y = np.arange(3)
a, b = delta[:, np.argsort(delta[0])]
c, d = ages("mecanismo", range(3), 365)

estilo()
fig, (left, right) = plt.subplots(1, 2, figsize=(ANCHO2, 58*MM), gridspec_kw={"width_ratios":[1.2,1]})
fig.subplots_adjust(left=.076, right=.985, bottom=.205, top=.77, wspace=.52)
for ax in (left, right):
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_axisbelow(True)
left.set_title("(a)  Thermal minus baseline, day 100", loc="left", weight="bold", pad=6)
left.grid(axis="y", color=".9", lw=.5)
left.vlines(x, a, b, color=".5", lw=.7)
left.plot(x, b, "o", ms=3.8, mfc="white", mew=.8, color=BERMELLON, zorder=3)
left.plot(x, a, "o", ms=2.2, mec="none", color=AZUL, zorder=4)
left.set(ylabel="Paired increase in age (d)", xlabel="Pairs ranked by increase for labelled water",
         xlim=(0,48), xticks=[1,10,20,30,40,47], ylim=(0, np.ceil(b.max()+.1)))
right.set_title("(b)  Bay-mean age, day 365", loc="left", weight="bold", pad=6)
right.grid(axis="x", color=".9", lw=.5)
right.hlines(y, c, d, lw=1.2, color=".5")
p2, = right.plot(d, y, "o", mfc="white", ms=5.8, color=BERMELLON, mew=1, label="Including initial water at elapsed time")
p1, = right.plot(c, y, "o", ms=3.4, mec="none", color=AZUL, label="Labelled water")
for pos, v, w in zip(y, c, d):
    right.annotate(f"{v:.1f} to {w:.1f}" if w-v > .05 else f"Both {v:.1f}", ((v+w)/2, pos),
                   xytext=(0, 7), textcoords="offset points", ha="left" if pos == 2 else "center", fontsize=6.5)
right.set(xlabel="Age (d)", xlim=(-2,255), ylim=(2.45,-.58), yticks=y,
          yticklabels=["Tide only","Tide + wind","Tide + wind\n+ rivers"])
fig.legend(handles=[p1,p2], loc="upper center", bbox_to_anchor=(.5,1.015), ncol=2, frameon=False, fontsize=7)
guarda(fig, "fig_age_restarts_v5", 190)
