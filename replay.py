"""Regenerate the reproduced cells of Supplementary Table1.xlsx (Sheet1) of
Zhang, Liu and Ge, Front. Oncol. 2026; 16:1905407, and compare every one with the file.

1. Time(month), the 98 favorable-prognosis rows (sheet rows 2-99):
   NumPy legacy RandomState, np.random.seed(42), the first 98 normal draws,
   value = 23.6596 + 0.3 * z, capped at 24 months, printed with 2 decimals.
2. Pathology ID, all 185 rows (sheet rows 2-186):
   Python's random module, random.seed(42), random.sample(range(1000, 10000), 185),
   written as "ICC-" + the number padded to 8 digits.

Reads supplementary_table1_sheet1.csv (a transcription of Sheet1), writes compare.csv
(published, exact generated value, diff), and exits non-zero on any mismatch.
"""

import csv
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

rows = list(csv.DictReader(open(HERE / "supplementary_table1_sheet1.csv", encoding="utf-8")))
favorable = [r for r in rows if r["Prognosis"] == "0"]
assert len(rows) == 185 and len(favorable) == 98
assert [int(r["sheet_row"]) for r in favorable] == list(range(2, 100))   # rows 2-99

out = []

# --- 1. Time(month), favorable group -----------------------------------------------
np.random.seed(42)
draws = np.random.normal(23.6596, 0.3, 98)        # draws 0-97
z = np.random.RandomState(42).standard_normal(98)
assert np.array_equal(draws, 23.6596 + 0.3 * z)  # normal(loc, scale) = loc + scale * z exactly
CAP = 24.0
t_ok = t_capped = 0
max_miss = 0.0
for i, r in enumerate(favorable):
    pub = float(r["Time(month)"])
    gen = float(draws[i])
    printed = round(min(gen, CAP), 2)
    ok = abs(printed - pub) < 1e-9
    t_ok += ok
    if gen > CAP:
        t_capped += ok
    else:
        max_miss = max(max_miss, abs(pub - gen))
    d = pub - gen
    out.append({"sheet_row": r["sheet_row"], "cell": f"B{r['sheet_row']}", "column": "Time(month)",
                "draw": i, "published": r["Time(month)"], "generated": repr(gen),
                "diff": "0" if d == 0 else f"{d:.2e}",
                "note": "generated value above 24, printed as the 24-month cap" if gen > CAP else ""})

# --- 2. Pathology ID, all rows --------------------------------------------------------
random.seed(42)
ids = random.sample(range(1000, 10000), 185)
id_ok = 0
for i, r in enumerate(rows):
    gen = "ICC-%08d" % ids[i]
    id_ok += gen == r["Pathology ID"]
    out.append({"sheet_row": r["sheet_row"], "cell": f"K{r['sheet_row']}", "column": "Pathology ID",
                "draw": i, "published": r["Pathology ID"], "generated": gen, "diff": "", "note": ""})

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print("Supplementary Table1.xlsx, Sheet1")
print("Time(month), favorable group, sheet rows 2-99:")
print("  np.random.seed(42); np.random.normal(23.6596, 0.3, 98), draws 0-97; capped at 24; 2 decimals")
print(f"  {t_ok} of 98 reproduced ({t_ok - t_capped} directly, {t_capped} at the 24-month cap"
      f" where the generated value exceeds 24)")
print(f"  largest |published - generated| below the cap: {max_miss:.5f} (printed step 0.01)")
print("Pathology ID, sheet rows 2-186:")
print("  random.seed(42); random.sample(range(1000, 10000), 185), as 'ICC-%08d'")
print(f"  {id_ok} of 185 reproduced")
n_ok, n = t_ok + id_ok, 98 + 185
print(f"\n{n_ok} of {n} cells reproduced.")
sys.exit(0 if n_ok == n else 1)
