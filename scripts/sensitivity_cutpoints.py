"""
Sensitivity of the cell assignment to the cut-points (Sections 5.1, 5.2, A.2)

1. 0.1 SD cut-point claim. Moves each cell boundary by +/- 0.1 standard
   deviations, one boundary at a time, and lists the countries whose cell
   changes. The paper states that such a shift changes the cell of at most one
   country. The script asserts that claim.

   The axes are in z units (sample SD, as in script 05), so 0.1 SD is 0.1 on
   the z scale. Cells use the same rule as script 05: a country on or above a
   boundary is on the high side (>=).

2. Median tie rule. With 29 countries each median is one country's own value
   (Estonia on the task-profile axis, Canada on the dualization axis), so the
   rule for ties always decides those two countries. Reports the cells and the
   Section 5.2 preference means (RTM 2022 Statlinks, as in script 07) under the
   rule used (>=, ties high) and the alternative (>, ties low).

Inputs
------
- data/processed/typology_positions.csv  (script 05)
- data/raw/2022_RTM.xlsx                 (sheets g3-5, g3-7)

Output
------
Printed only.
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np
import pandas as pd
from openpyxl import load_workbook

from utils import PROCESSED_DIR, RAW_DIR, NAME_TO_ISO3, CLUSTER_SHORT

typo = pd.read_csv(PROCESSED_DIR / "typology_positions.csv")
X, Y = typo["z_task_profile"], typo["z_dualization"]
MED_X, MED_Y = X.median(), Y.median()


def cells(bx, by, ties_high=True):
    """Cell 1-4 for boundaries bx (task) and by (dualization), in z units."""
    if ties_high:
        comp, deep = X >= bx, Y >= by
    else:
        comp, deep = X > bx, Y > by
    return pd.Series(np.where(comp & ~deep, 1, np.where(comp & deep, 2,
                     np.where(~comp & ~deep, 3, 4))), index=typo.index)


base = cells(MED_X, MED_Y)
assert (base == typo["cluster"]).all(), "cells do not reproduce script 05"

# ── 1. 0.1 SD shifts, one boundary at a time ────────────────────────────────
print("1. Moving one cell boundary by 0.1 SD (z units), ties on the high side")
max_moved = 0
for axis, d in [("task-profile", +0.1), ("task-profile", -0.1),
                ("dualization", +0.1), ("dualization", -0.1)]:
    bx = MED_X + d if axis == "task-profile" else MED_X
    by = MED_Y + d if axis == "dualization" else MED_Y
    new = cells(bx, by)
    moved = typo.loc[new != base, "country_iso3"].tolist()
    detail = ", ".join(f"{c} (Cell {base[i]} -> Cell {new[i]})"
                       for i, c in zip(typo.index[new != base], moved))
    print(f"  {axis:13s} boundary {d:+.1f} SD: {detail or 'no change'}")
    max_moved = max(max_moved, len(moved))
assert max_moved <= 1, "a 0.1 SD shift moves more than one country"
print(f"  Largest number of countries moved by one shift: {max_moved}")

# ── 2. Tie rule ─────────────────────────────────────────────────────────────
on_x = typo.loc[np.isclose(X, MED_X), "country_iso3"].tolist()
on_y = typo.loc[np.isclose(Y, MED_Y), "country_iso3"].tolist()
print(f"\n2. Tie rule. On the task-profile median: {', '.join(on_x)}; "
      f"on the dualization median: {', '.join(on_y)}")


def parse_rtm_sheet(ws, value_col, start_row, end_row):
    """Same parsing as scripts/07_descriptive.py."""
    records = {}
    for row in ws.iter_rows(min_row=start_row, max_row=end_row,
                            max_col=max(value_col, 1) + 1, values_only=False):
        name_cell = row[0].value
        val_cell = row[value_col - 1].value if value_col <= len(row) else None
        if name_cell and val_cell and name_cell != "Average":
            iso3 = NAME_TO_ISO3.get(str(name_cell).strip())
            if iso3:
                try:
                    records[iso3] = float(val_cell)
                except (ValueError, TypeError):
                    pass
    return records


wb = load_workbook(RAW_DIR / "2022_RTM.xlsx", data_only=True)
redist = parse_rtm_sheet(wb["g3-5"], value_col=2, start_row=25, end_row=53)
edu = parse_rtm_sheet(wb["g3-7"], value_col=6, start_row=36, end_row=62)

for label, ties_high in [(">= (ties high; used in the paper)", True),
                         ("> (ties low)", False)]:
    c = cells(MED_X, MED_Y, ties_high)
    d = typo.assign(cell=c, redist=typo["country_iso3"].map(redist),
                    edu=typo["country_iso3"].map(edu))
    rtm = d.dropna(subset=["redist", "edu"])
    print(f"\n  Rule {label}")
    for k in [1, 2, 3, 4]:
        members = sorted(d.loc[d["cell"] == k, "country_iso3"])
        g = rtm[rtm["cell"] == k]
        print(f"    {CLUSTER_SHORT[k]}: {', '.join(members)}")
        print(f"      RTM countries {len(g)}; redistribution {g['redist'].mean():.1f}; "
              f"education {g['edu'].mean():.1f}")
    disp, comp = rtm[rtm["cell"] >= 3], rtm[rtm["cell"] <= 2]
    print(f"    Displacement (Cells 3-4, n = {len(disp)}) vs complementarity "
          f"(Cells 1-2, n = {len(comp)}), averaged across countries:")
    print(f"      redistribution {disp['redist'].mean():.1f} vs {comp['redist'].mean():.1f}; "
          f"education {disp['edu'].mean():.1f} vs {comp['edu'].mean():.1f}")
