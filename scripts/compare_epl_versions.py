"""
Compare the typology under three versions of the OECD EPL data

A: April 2026 download, 2019 values (before the OECD's revision)
B: revised data, 2019 values (used by the pipeline)
C: revised data, 2023 values

For each version, reports the cells, the correlation between the two axes, the
median countries, the countries a 0.1 SD shift of a cell boundary moves, and the
Section 5.2 preference means (RTM 2022) under both tie rules. Nothing in
data/processed/ is changed.

Inputs
------
- data/raw/oecd_epl_v4.csv and the revised EPL file (see EPL_FILES in utils.py)
- data/processed/task_profile.csv          (script 02)
- data/processed/typology_positions.csv    (script 05; checked against B)
- data/raw/2022_RTM.xlsx

Output
------
- validation/epl_version_comparison.txt
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np
import pandas as pd
from openpyxl import load_workbook
from scipy import stats

from utils import PROCESSED_DIR, RAW_DIR, ROOT_DIR, NAME_TO_ISO3, read_epl_gap

VERSIONS = {
    "A": ("2026-04", 2019, "April 2026 download, 2019 values"),
    "B": ("2026-12", 2019, "revised data, 2019 values (used by the pipeline)"),
    "C": ("2026-12", 2023, "revised data, 2023 values"),
}
OUT = ROOT_DIR / "validation" / "epl_version_comparison.txt"

lines = []


def say(text=""):
    print(text)
    lines.append(text)


def parse_rtm_sheet(ws, value_col, start_row, end_row):
    """Same parsing as scripts/07_descriptive.py."""
    records = {}
    for row in ws.iter_rows(min_row=start_row, max_row=end_row, values_only=True):
        iso3 = NAME_TO_ISO3.get(str(row[0]).strip()) if row[0] else None
        if iso3 and row[0] != "Average" and row[value_col - 1]:
            try:
                records[iso3] = float(row[value_col - 1])
            except (ValueError, TypeError):
                pass
    return records


def cells(d, ties_high=True, shift_task=0.0, shift_gap=0.0):
    """Cell 1-4 from median splits; same rule as script 05 when ties_high."""
    x, y = d["z_task_profile"], d["z_dualization"]
    bx, by = x.median() + shift_task, y.median() + shift_gap
    comp, deep = (x >= bx, y >= by) if ties_high else (x > bx, y > by)
    return pd.Series(np.where(comp, np.where(deep, 2, 1), np.where(deep, 4, 3)),
                     index=d.index)


def zscore(s):
    return (s - s.mean()) / s.std()


task = pd.read_csv(PROCESSED_DIR / "task_profile.csv")[["country_iso3", "task_profile_pc1"]]
wb = load_workbook(RAW_DIR / "2022_RTM.xlsx", data_only=True)
redist = parse_rtm_sheet(wb["g3-5"], value_col=2, start_row=25, end_row=53)
edu = parse_rtm_sheet(wb["g3-7"], value_col=6, start_row=36, end_row=62)

data = {}
for v, (source, year, _) in VERSIONS.items():
    d = task.merge(read_epl_gap(source, year), on="country_iso3").set_index("country_iso3")
    assert len(d) == 29, f"version {v}: {len(d)} countries"
    d["z_task_profile"] = zscore(d["task_profile_pc1"])
    d["z_dualization"] = zscore(d["dualization_gap"])
    d["cell"] = cells(d)
    d["redist"], d["edu"] = d.index.map(redist), d.index.map(edu)
    data[v] = d

committed = pd.read_csv(PROCESSED_DIR / "typology_positions.csv").set_index("country_iso3")
assert (data["B"]["cell"] == committed["cluster"].reindex(data["B"].index)).all(), \
    "version B does not reproduce typology_positions.csv"

say("Typology under three versions of the OECD EPL data (Version 4)")
say("Written by scripts/compare_epl_versions.py")

for v, (_, _, label) in VERSIONS.items():
    d = data[v]
    say(f"\n\n{v}: {label}")

    say("\nCells (ties high, as in the paper)")
    for k in (1, 2, 3, 4):
        say(f"- Cell {k}: {', '.join(sorted(d.index[d['cell'] == k]))}")
    if v != "A":
        a = data["A"]["cell"].reindex(d.index)
        moved = [f"{c} (Cell {a[c]} to {d['cell'][c]})"
                 for c in sorted(d.index[a != d["cell"]])]
        say(f"- Moved compared with A: {', '.join(moved) or 'none'}")

    r, p = stats.pearsonr(d["task_profile_pc1"], d["dualization_gap"])
    say("\nAxes")
    say(f"- Correlation between the axes: r = {r:.2f} (p = {p:.2f})")
    for col, name in (("task_profile_pc1", "Task-profile"), ("dualization_gap", "Gap")):
        m = d[col].median()
        say(f"- {name} median: {m:.3f} ({', '.join(d.index[np.isclose(d[col], m)])})")

    say("\nMoving one boundary by 0.1 SD")
    for name, st, sg in (("Task-profile +0.1", .1, 0), ("Task-profile -0.1", -.1, 0),
                         ("Gap +0.1", 0, .1), ("Gap -0.1", 0, -.1)):
        new = cells(d, True, st, sg)
        moved = [f"{c} (Cell {d['cell'][c]} to {new[c]})" for c in d.index[new != d["cell"]]]
        say(f"- {name}: {', '.join(moved) or 'no change'}")

    for ties_high, rule in ((True, "ties high, as in the paper"), (False, "ties low")):
        g = d.assign(cell=cells(d, ties_high)).dropna(subset=["redist", "edu"])
        say(f"\nSection 5.2 means, {rule}")
        for k in (1, 2, 3, 4):
            s = g[g["cell"] == k]
            say(f"- Cell {k}: {len(s)} countries; redistribution {s['redist'].mean():.1f}; "
                f"education {s['edu'].mean():.1f}")
        disp, comp = g[g["cell"] >= 3], g[g["cell"] <= 2]
        say(f"- Displacement ({len(disp)} countries): redistribution "
            f"{disp['redist'].mean():.1f}; education {disp['edu'].mean():.1f}")
        say(f"- Complementarity ({len(comp)} countries): redistribution "
            f"{comp['redist'].mean():.1f}; education {comp['edu'].mean():.1f}")

OUT.parent.mkdir(exist_ok=True)
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"\nSaved {OUT}")
