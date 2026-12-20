"""Draw the Kaplan-Meier curves recomputed from Supplementary Table1.xlsx on the published
Figure 4 (six panels of disease-free survival against time in months).

Reads Figure 4 from the article PDF (sources/10.3389--fonc.2026.1905407.pdf, its 1771 x 805 raster image
on page 8), supplementary_table1_sheet1.csv and compare.csv, and writes
overlays/figure_4_overlay.png: the published figure on top, the same figure with the sheet's
curves drawn on it below.

The axes are calibrated from the figure's own labelled ticks (constants below), never from the
data. Run with --check-ticks to draw a short mark at every labelled tick value instead, to see
that the calibration sits on the published ticks.
"""

import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3389--fonc.2026.1905407.pdf"
CHECK = "--check-ticks" in sys.argv

# --- calibration, in pixels of the embedded 1771 x 805 image ----------------------------
# Measured on panel A (top left): the x-axis tick labelled "0" is at x = 105.00 and the tick
# labelled "90" at x = 523.59; the y-axis tick labelled "0.00" is at y = 219.68 and the tick
# labelled "0.75" at y = 101.30 (the "1.00" tick is hidden under the curves' starting line).
# The other panels repeat panel A's axes, shifted by whole pixels: the x ticks of panels
# B and E start at 715.00 (+610) and of C and F at 1324.00 (+1219); the y ticks of the bottom
# row (D, E, F) are 492 pixels lower (0.00 at 711.68, 0.75 at 593.30).
X0_PX, X90_PX = 105.00, 523.59
Y0_PX, Y75_PX = 219.68, 101.30
DX = {"A": 0, "B": 610, "C": 1219, "D": 0, "E": 610, "F": 1219}
DY = {"A": 0, "B": 0, "C": 0, "D": 492, "E": 492, "F": 492}


def to_px(panel, t, s):
    x = X0_PX + DX[panel] + (np.asarray(t) / 90.0) * (X90_PX - X0_PX)
    y = Y0_PX + DY[panel] + (np.asarray(s) / 0.75) * (Y75_PX - Y0_PX)
    return x, y


# --- the sheet -----------------------------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "supplementary_table1_sheet1.csv", encoding="utf-8")))
time = np.array([float(r["Time(month)"]) for r in rows])
event = np.array([r["Prognosis"] == "1" for r in rows])
reproduced = {int(r["sheet_row"]) for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))
              if r["column"] == "Time(month)"}
is_rep = np.array([int(r["sheet_row"]) in reproduced for r in rows])

CUT = {"NLR": 3.52, "PLR": 141.35, "SII": 710.56, "LMR": 3.91}   # stated in the Results


def num(c):
    return np.array([float(r[c]) for r in rows])


# group 1 = the group the Results text says has lower DFS
GROUP1 = {"A": np.array([r["Child-Pugh class"] == "B" for r in rows]),
          "B": np.array([r["Differentiation Grade"] == "Poor differentiation" for r in rows]),
          "C": num("NLR") > CUT["NLR"], "D": num("PLR") > CUT["PLR"],
          "E": num("SII") > CUT["SII"], "F": num("LMR") < CUT["LMR"]}


def km(t, e):
    """Kaplan-Meier step function: (times, survival) including the start at (0, 1)."""
    xs, ys, s = [0.0], [1.0], 1.0
    for u in np.unique(t[e]):
        at_risk = np.sum(t >= u)
        d = np.sum((t == u) & e)
        s *= 1 - d / at_risk
        xs.append(u)
        ys.append(s)
    xs.append(t.max())
    ys.append(s)
    return np.array(xs), np.array(ys)


def surv_at(xs, ys, t):
    return ys[np.searchsorted(xs, t, side="right") - 1]


# --- the published figure ------------------------------------------------------------------
doc = fitz.open(PDF)
xref = next(x[0] for page in doc for x in page.get_images() if (x[2], x[3]) == (1771, 805))
pix = fitz.Pixmap(doc, xref)
img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]

H, W = img.shape[:2]
fig, axes = plt.subplots(2, 1, figsize=(W / 100, 2 * H / 100 + 0.9), dpi=100)
for ax in axes:
    ax.imshow(img)
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
axes[0].set_title("Figure 4 as published", fontsize=13)

ax = axes[1]
if CHECK:
    for p in DX:
        for t in range(0, 91, 6):
            x, y = to_px(p, t, 0)
            ax.plot([x, x], [y + 2, y + 9], color="magenta", lw=1)
        for s in (0, 0.25, 0.5, 0.75, 1.0):
            x, y = to_px(p, 0, s)
            ax.plot([x - 30, x - 22], [y, y], color="magenta", lw=1)
else:
    for p, g1 in GROUP1.items():
        for grp, sel, ls in ((0, ~g1, "-"), (1, g1, "--")):
            xs, ys = km(time[sel], event[sel])
            px, py = to_px(p, xs, ys)
            ax.step(px, py, where="post", color="black", lw=1.4, ls=ls)
            # every sheet time on its group's curve: red = reproduced cell, blue = other cell
            t = time[sel]
            for mask, colour in ((is_rep[sel], "red"), (~is_rep[sel], "blue")):
                tx, ty = to_px(p, t[mask], surv_at(xs, ys, t[mask]))
                ax.plot(tx, ty, ls="none", marker="|", ms=7, mew=1.2, color=colour)
        # the sheet's group sizes, beside the figure's legend
        x, y = to_px(p, 38, 0.95)
        ax.text(x, y, f"sheet: n = {int((~g1).sum())} (group 0), {int(g1.sum())} (group 1)",
                fontsize=8, color="black", ha="left", va="center",
                bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
    ax.plot([], [], color="black", lw=1.4, ls="-", label="Kaplan-Meier curve from the sheet, group 0")
    ax.plot([], [], color="black", lw=1.4, ls="--", label="Kaplan-Meier curve from the sheet, group 1")
    ax.plot([], [], ls="none", marker="|", ms=9, mew=1.5, color="red",
            label="sheet time reproduced by np.random.seed(42) (favorable group, 22.87-24 months)")
    ax.plot([], [], ls="none", marker="|", ms=9, mew=1.5, color="blue",
            label="other sheet time (unfavorable group, 7-12 months, events)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.075), ncol=2, fontsize=9, frameon=False)
ax.set_title("Figure 4 with the Kaplan-Meier curves of Supplementary Table1.xlsx drawn on it: "
             "the sheet's 185 times end at 24 months, its 87 events at or before 12 months; "
             "the published curves run to 84 months", fontsize=11)
fig.subplots_adjust(left=0.005, right=0.995, top=0.965, bottom=0.04, hspace=0.08)
out = HERE / ("sources/figure_4_tick_check.png" if CHECK else "overlays/figure_4_overlay.png")
out.parent.mkdir(exist_ok=True)
fig.savefig(out, dpi=100)
print(f"wrote {out.relative_to(HERE)}")
