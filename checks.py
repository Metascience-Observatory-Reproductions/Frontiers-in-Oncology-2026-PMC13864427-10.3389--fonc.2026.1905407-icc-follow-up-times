"""Consistency checks on Supplementary Table1.xlsx (Sheet1) that need no generator, plus the
comparison of the sheet with Figure 4's number-at-risk tables.

Reads supplementary_table1_sheet1.csv and figure_4_number_at_risk.csv (transcribed from the
published Figure 4); writes figure_comparison.csv. Printed values quoted from the article are
typed in below, each with its table or section.
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "supplementary_table1_sheet1.csv", encoding="utf-8")))
prog = np.array([int(r["Prognosis"]) for r in rows])
time = np.array([float(r["Time(month)"]) for r in rows])
unf, fav = prog == 1, prog == 0


def col(name):
    return np.array([float(r[name]) for r in rows])


def cat(name):
    return np.array([r[name] for r in rows])


print("1. The sheet is the analysed dataset: Tables 1 and 2 recomputed from its 185 rows")
print(f"   rows: {len(rows)}; unfavorable (Prognosis 1): {unf.sum()}; favorable (Prognosis 0): {fav.sum()}")
# Table 2 and the continuous rows of Table 1: printed (unfavorable mean, SD, favorable mean, SD, t)
PRINTED = {"Age": (56.37, 7.24, 57.15, 7.55, 0.715), "BMI": (24.02, 1.68, 23.78, 1.41, 1.056),
           "NLR": (3.97, 1.18, 3.16, 1.07, 4.896), "PLR": (150.58, 27.31, 130.14, 23.38, 5.484),
           "SIRI": (1.45, 0.48, 1.39, 0.42, 0.907), "SII": (719.23, 33.97, 702.08, 30.15, 3.638),
           "LMR": (3.57, 1.22, 4.32, 1.42, 3.829), "CAR": (0.50, 0.16, 0.47, 0.14, 1.360)}
n_ms = n_t_sheet = n_t_summary = 0
print("   variable | printed mean±SD (unfav; fav) | sheet mean±SD | printed |t| | t from sheet rows | t from printed mean±SD")
for k, (m1, s1, m2, s2, tp) in PRINTED.items():
    x = col(k)
    a, b = x[unf], x[fav]
    sheet = (round(a.mean(), 2), round(a.std(ddof=1), 2), round(b.mean(), 2), round(b.std(ddof=1), 2))
    same = sheet == (m1, s1, m2, s2)
    n_ms += same
    t_rows = abs(stats.ttest_ind(a, b).statistic)
    t_sum = abs(stats.ttest_ind_from_stats(m1, s1, 87, m2, s2, 98).statistic)
    n_t_sheet += round(t_rows, 3) == tp
    n_t_summary += round(t_sum, 3) == tp
    print(f"   {k:5s} | {m1}±{s1}; {m2}±{s2} | {sheet[0]}±{sheet[1]}; {sheet[2]}±{sheet[3]} "
          f"{'same' if same else 'DIFFERENT'} | {tp} | {t_rows:.3f} | {t_sum:.3f}")
print(f"   {n_ms} of 8 printed mean±SD pairs equal the sheet's (2 decimals).")
print(f"   {n_t_summary} of 8 printed t values equal Student's t computed from the printed, rounded mean±SD and n;")
print(f"   {n_t_sheet} of 8 equal Student's t computed from the sheet's rows.")

# Table 1 categorical rows: printed (unfavorable count of first level, favorable count, chi2)
CATS = {"Gender": ("Male", 48, 52, 0.083), "Education Level": ("Junior high and below", 34, 30, 1.461),
        "Smoking History": ("Yes", 37, 41, 0.009), "Drinking History": ("Yes", 34, 46, 1.160),
        "Hypertension History": ("Yes", 26, 33, 0.305), "Diabetes History": ("Yes", 30, 35, 0.031),
        "Child-Pugh class": ("A", 34, 57, 6.715), "TNM Stage": ("I", 36, 70, 17.008),
        "Maximum Tumor Diameter": (">5 cm", 52, 37, 8.947), "Tumor Number": ("Single", 56, 64, 0.018),
        "Differentiation Grade": ("Poor differentiation", 57, 25, 29.891),
        "Tumor Location": ("Left lobe", 39, 43, 0.278), "Surgical Approach": ("Open surgery", 41, 44, 0.092),
        "Vascular Invasion": ("Yes", 59, 30, 25.552)}
n_counts = n_chi = 0
for k, (lvl, cu, cf, chi_p) in CATS.items():
    v = cat(k)
    levels = sorted(set(v))
    tab = np.array([[np.sum((v == L) & unf), np.sum((v == L) & fav)] for L in levels])
    chi = stats.chi2_contingency(tab, correction=False)[0]
    ok_c = (np.sum((v == lvl) & unf), np.sum((v == lvl) & fav)) == (cu, cf)
    n_counts += ok_c
    n_chi += round(chi, 3) == chi_p
print(f"   Table 1 categorical rows: {n_counts} of 14 printed count pairs and {n_chi} of 14 printed chi-square"
      " values (Pearson, no continuity correction) equal the sheet's.")
print("   Table 1 also lists 'Adjuvant therapy' (YES 40 / 51); the sheet has no such column.")

print("\n2. Follow-up times (Results, survival analysis: 'ranging from 7 to 24 months (mean: 17.81 ± 1.65 months)')")
print(f"   sheet, all 185: min {time.min():.2f}, max {time.max():.2f}, mean {time.mean():.2f}, SD {time.std(ddof=1):.2f}")
print(f"   favorable 98: {time[fav].min():.2f}-{time[fav].max():.2f}, mean {time[fav].mean():.2f}; "
      f"unfavorable 87: {time[unf].min():.2f}-{time[unf].max():.2f}, mean {time[unf].mean():.2f}")
print(f"   rows at exactly 24.00 (favorable): {np.sum(time[fav] == 24)}; rows at exactly 12.00 (unfavorable): "
      f"{np.sum(time[unf] == 12)}; unfavorable rows above 12: {np.sum(time[unf] > 12)}")

print("\n3. The 24-month cap in the favorable group")
z = np.random.RandomState(42).standard_normal(98)   # only to locate the capped rows
g = 23.6596 + 0.3 * z
capped = time[fav] == 24
print(f"   sheet rows at 24.00: {[int(i) + 2 for i in np.where(capped)[0]]}")
print(f"   generated value at those rows: {np.round(g[capped], 3).tolist()} (all above 24)")
print(f"   generated values above 24 at other rows: {int(np.sum((g > 24) & ~capped))}; "
      f"largest generated value at the other 90 rows: {g[~capped].max():.3f}")

y_f, keep = time[fav], ~capped
lo = np.max(y_f[keep] - 0.005 - 0.3 * z[keep])
hi = np.min(y_f[keep] + 0.005 - 0.3 * z[keep])
print(f"   with SD 0.3, every mean from {lo:.5f} to {hi:.5f} reproduces all 90 uncapped values")
miss = np.abs(y_f - (23.66 + 0.3 * z))[keep]
j = int(np.argmax(miss))
print(f"   with mean 23.66 the largest miss is {miss[j]:.4f} at sheet row {int(np.where(keep)[0][j]) + 2} "
      f"({miss[j] - 0.005:.4f} beyond half the 0.01 rounding step)")

print("\n4. Unfavorable-group times are not a linear map of seed-42 normal draws")
zz = np.random.RandomState(42).standard_normal(5000 + 87)
y = time[unf]
m = y < 12
best = []
for off in range(5000):
    x = zz[off:off + 87][m]
    A = np.vstack([np.ones(m.sum()), x]).T
    c = np.linalg.lstsq(A, y[m], rcond=None)[0]
    best.append((np.abs(A @ c - y[m]).max(), off))
best.sort()
print(f"   over start positions 0-4999, the best straight-line fit to the {m.sum()} values below 12 leaves a "
      f"largest residual of {best[0][0]:.2f} months (start {best[0][1]}); a reproduction needs 0.005")

print("\n5. Kaplan-Meier cutoffs (Results: 'NLR = 3.52, PLR = 141.35, SII = 710.56, and LMR = 3.91')")
CUT = {"NLR": 3.52, "PLR": 141.35, "SII": 710.56, "LMR": 3.91}
for k, c in CUT.items():
    x = col(k)
    print(f"   {k}: stated cutoff {c}; sheet median {np.median(x):g}; sheet rows below / above the stated cutoff: "
          f"{np.sum(x < c)} / {np.sum(x > c)}")

lmr = col("LMR")
splits = sorted({(int(np.sum(lmr < v)), int(np.sum(lmr >= v))) for v in np.unique(lmr)}
                | {(int(np.sum(lmr <= v)), int(np.sum(lmr > v))) for v in np.unique(lmr)})
has = any(set(sp) == {37, 148} for sp in splits)
print(f"   LMR: a threshold that splits the sheet 148 / 37 (Figure 4F): {'exists' if has else 'none'}")

print("\n6. Figure 4 number-at-risk tables compared with the sheet")
# group 1 = the group the Results text says has lower DFS
GROUPS = {"A": ("Child-Pugh class", lambda: cat("Child-Pugh class") == "B"),
          "B": ("Differentiation Grade", lambda: cat("Differentiation Grade") == "Poor differentiation"),
          "C": ("NLR", lambda: col("NLR") > CUT["NLR"]),
          "D": ("PLR", lambda: col("PLR") > CUT["PLR"]),
          "E": ("SII", lambda: col("SII") > CUT["SII"]),
          "F": ("LMR", lambda: col("LMR") < CUT["LMR"])}
fig = list(csv.DictReader(open(HERE / "figure_4_number_at_risk.csv", encoding="utf-8")))
TIMES = list(range(0, 91, 6))
out = []
for r in fig:
    p, grp = r["panel"], int(r["group"])
    in1 = GROUPS[p][1]()
    sel = in1 if grp == 1 else ~in1
    pub = [int(r[f"t{t}"]) for t in TIMES]
    sheet = [int(np.sum(time[sel] >= t)) for t in TIMES]
    agree = sum(a == b for a, b in zip(pub, sheet))
    last_fig = max(t for t, n in zip(TIMES, pub) if n > 0)
    out.append({"panel": p, "variable": r["variable"], "group": grp,
                "figure_n": pub[0], "sheet_n": sheet[0],
                "figure_at_risk_24": pub[4], "sheet_at_risk_24": sheet[4],
                "figure_at_risk_48": pub[8], "sheet_at_risk_48": sheet[8],
                "figure_last_time_with_patients_at_risk": last_fig,
                "sheet_longest_time": float(time[sel].max()),
                "time_points_agreeing": f"{agree} of {len(TIMES)}",
                "figure_at_risk": " ".join(map(str, pub)), "sheet_at_risk": " ".join(map(str, sheet))})
with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)
pairs = [(t, int(a), int(b)) for o in out for t, a, b in
         zip(TIMES, o["figure_at_risk"].split(), o["sheet_at_risk"].split())]
n0_rows = [f"{o['panel']}{o['group']}" for o in out if o["figure_n"] == o["sheet_n"]]
agree_pos = sum(a == b and a > 0 for t, a, b in pairs)
agree_zero = sum(a == b == 0 for t, a, b in pairs)
t_pos = sorted({t for t, a, b in pairs if a == b and a > 0})
first_drop = min(t for o in out for t, n in zip(TIMES, map(int, o["figure_at_risk"].split())) if n < o["figure_n"])
print("   panel group | n figure / sheet | at risk at 24 mo figure / sheet | at 48 mo | figure's last time at risk / sheet's longest time")
for o in out:
    print(f"   {o['panel']} {o['variable']:22s} {o['group']} | {o['figure_n']:3d} / {o['sheet_n']:3d} | "
          f"{o['figure_at_risk_24']:3d} / {o['sheet_at_risk_24']:3d} | {o['figure_at_risk_48']:3d} / "
          f"{o['sheet_at_risk_48']:3d} | {o['figure_last_time_with_patients_at_risk']} / {o['sheet_longest_time']:g}")
print(f"   group sizes at time 0 agree in {len(n0_rows)} of 12 rows ({', '.join(n0_rows)}; panel+group).")
print(f"   number-at-risk entries (16 time points x 12 rows = {len(pairs)}): {agree_pos} agree with a nonzero count "
      f"(at months {t_pos}), {agree_zero} agree because both are 0, {len(pairs) - agree_pos - agree_zero} differ.")
print(f"   The figure's numbers at risk first fall at {first_drop} months and stay above 0 up to "
      f"{max(o['figure_last_time_with_patients_at_risk'] for o in out)} months;")
print(f"   the sheet's longest time is {time.max():g} months and all {unf.sum()} of its events (Prognosis 1) "
      f"are at or before {time[unf].max():g} months.")

print("\n7. Categorical columns against the uniform draws of the two seed-42 streams")
import random  # noqa: E402

random.seed(42)
random.sample(range(1000, 10000), 185)          # the Pathology IDs (replay.py)
streams = {"Python random, after the ID sample": np.array([random.random() for _ in range(4000)])}
r = np.random.RandomState(42)
streams["NumPy seed 42, fresh"] = r.random_sample(4000)
r = np.random.RandomState(42)
r.normal(size=98)                                # the favorable-group times (replay.py)
streams["NumPy seed 42, after the 98 normal draws"] = r.random_sample(4000)
CATCOLS = [c for c in rows[0] if c not in ("sheet_row", "Prognosis", "Time(month)", "Pathology ID", "Age", "BMI",
                                           "NLR", "PLR", "SIRI", "SII", "LMR", "CAR")]


def max_window_corr(u, yv, n_off):
    n = len(yv)
    yc = (yv - yv.mean()) / yv.std()
    win = np.lib.stride_tricks.sliding_window_view(u, n)[:n_off]
    wc = (win - win.mean(1, keepdims=True)) / win.std(1, keepdims=True)
    return np.abs(wc @ yc / n).max()


worst = {}
for name, u in streams.items():
    m = 0.0
    for c in CATCOLS:
        v = cat(c)
        for sel in (fav, unf, np.ones(len(rows), bool)):
            for lvl in sorted(set(v)):
                yv = (v[sel] == lvl).astype(float)
                if 0 < yv.mean() < 1:
                    m = max(m, max_window_corr(u, yv, 3800))
    worst[name] = m
    print(f"   {name}: largest |correlation| of any level indicator ({len(CATCOLS)} columns; favorable, unfavorable or all rows) "
          f"with draws at start positions 0-3799: {m:.2f}")
print(f"   (an indicator drawn as u < p correlates with u at sqrt(3p(1-p)): {np.sqrt(3 * 0.2 * 0.8):.2f} at p = 0.2, "
      f"{np.sqrt(3 * 0.25):.2f} at p = 0.5; the sheet's level shares lie between "
      f"{min(min(np.mean(cat(c) == L), 1 - np.mean(cat(c) == L)) for c in CATCOLS for L in set(cat(c))):.2f} and 0.5)")
