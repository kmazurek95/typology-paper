"""
Figures quoted in the text of the paper that no other script prints.

Each figure is computed from files in this repository and printed next to the
value the paper reports, with a check that the two agree at the paper's
rounding. Inputs:
- data/raw/oecd_epl_DSD_EPL-DF_EPL_all-versions_all-years_downloaded_2026-12-04.csv
  (revised OECD EPL data, all versions; used in the paper)
- data/raw/oecd_epl_v4.csv (OECD EPL Version 4, downloaded April 2026)
- data/processed/typology_positions.csv (written by 05_merge_typology.py)
- data/raw/2022_RTM.xlsx (sheets g3-5 and g3-7, parsed as in 07_descriptive.py)
- data/processed/eurostat_emp_by_isco.csv and eurostat_emp_by_isco_gbr.csv
  (committed Eurostat lfsa_eisn2 values, read by 03b_validate_aioe.py)

Writes nothing; prints to screen.
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

from openpyxl import load_workbook
from scipy import stats

from utils import EPL_FILES, PROCESSED_DIR, RAW_DIR, NAME_TO_ISO3, ISO2_TO_ISO3

results = []


def check(label, computed, reported, decimals=2):
    ok = round(computed, decimals) == round(reported, decimals)
    results.append(ok)
    print(f"  {label:<38} computed {computed:8.4f}   paper {reported:5.{decimals}f}   "
          f"{'match' if ok else 'MISMATCH'}")


def check_equal(label, computed, reported):
    """Exact agreement, for counts, ranks, years, yes/no and lists of countries."""
    ok = computed == reported
    results.append(ok)
    show = lambda v: (", ".join(sorted(v)) or "none") if isinstance(v, (set, frozenset)) else v
    print(f"  {label:<38} computed {show(computed)!s:<10} paper {show(reported)!s:<10} "
          f"{'match' if ok else 'MISMATCH'}")


def epl(source):
    return pd.read_csv(EPL_FILES[source])


def series(d, version, measure, country):
    s = d[(d["VERSION"] == version) & (d["MEASURE"] == measure) & (d["REF_AREA"] == country)]
    return s.set_index("TIME_PERIOD")["OBS_VALUE"].sort_index()


rev = epl("2026-12")
apr = epl("2026-04")

# ── 1. Italy, 2018 (Version 4, revised data) ───────────────────────────────
print("1. Italy, 2018, EPL Version 4 (revised data)")
eprc = series(rev, "VERSION4", "EPL_OV", "ITA")[2018]
ept = series(rev, "VERSION4", "EPL_T", "ITA")[2018]
check("EPRC", eprc, 2.76)
check("EPT", ept, 1.72)
check("gap (EPRC - EPT)", eprc - ept, 1.04)
eprc_a = series(apr, "VERSION4", "EPL_OV", "ITA")[2018]
ept_a = series(apr, "VERSION4", "EPL_T", "ITA")[2018]
print(f"  (April 2026 download: EPRC {eprc_a:.4f}, EPT {ept_a:.4f}, gap {eprc_a - ept_a:.4f})")

# ── 2. Spain, Version 3 series ──────────────────────────────────────────────
print("\n2. Spain, EPL Version 3 (revised data): gap = EPRC - EPT by year")
gap3 = (series(rev, "VERSION3", "EPL_OV", "ESP") - series(rev, "VERSION3", "EPL_T", "ESP")).dropna()
for yr, g in gap3.items():
    print(f"  {yr}: {g:7.4f}{'  negative' if g < 0 else ''}")
neg_before = bool((gap3[gap3.index < 2012] < 0).all())
neg_from = bool((gap3[gap3.index >= 2012] < 0).any())
results.append(neg_before)
print(f"  Paper: negative before 2012.  Every year before 2012 negative: "
      f"{'yes (match)' if neg_before else 'no (MISMATCH)'}")
print(f"  Any year from 2012 on also negative: {'yes' if neg_from else 'no'}"
      f"{' (the paper implies the gap is not negative from 2012)' if neg_from else ''}")

# ── 3. 2019 EPRC, April vs December downloads ───────────────────────────────
print("\n3. 2019 EPRC (Version 4): countries whose value differs between the "
      "April and December 2026 downloads")


def eprc_2019(d):
    s = d[(d["VERSION"] == "VERSION4") & (d["MEASURE"] == "EPL_OV") & (d["TIME_PERIOD"] == 2019)
          & (d["REF_AREA"] != "OECD")]
    return s.set_index("REF_AREA")["OBS_VALUE"]


typology_29 = set(pd.read_csv(PROCESSED_DIR / "typology_positions.csv")["country_iso3"])
both = pd.concat({"april": eprc_2019(apr), "december": eprc_2019(rev)}, axis=1).dropna()
changed = both[~np.isclose(both["april"], both["december"], rtol=0, atol=1e-6)]
for c, r in changed.iterrows():
    print(f"  {c}: April {r['april']:.4f}  December {r['december']:.4f}  "
          f"change {r['december'] - r['april']:+.4f}"
          f"{'' if c in typology_29 else '   (not one of the 29 typology countries)'}")
paper_set = {"BEL", "CAN", "LTU", "POL", "USA"}
found = set(changed.index) & typology_29
ok = found == paper_set
results.append(ok)
print(f"  Paper: {', '.join(sorted(paper_set))}.  Computed, among the 29 typology countries: "
      f"{', '.join(sorted(found))}.  {'match' if ok else 'MISMATCH'}")
if not ok:
    print(f"    in paper only: {sorted(paper_set - found)}; computed only: {sorted(found - paper_set)}")
print(f"  ({len(both)} countries have a 2019 EPRC in both downloads; "
      f"{len(changed)} differ, {len(changed) - len(found)} of them outside the 29)")

# ── 4. Germany relative to the medians (z-scores) ───────────────────────────
typo = pd.read_csv(PROCESSED_DIR / "typology_positions.csv").set_index("country_iso3")
z = typo[["z_task_profile", "z_dualization"]]
print("\n4. Germany: distance above the median, in standard deviations")
check("task profile (z minus median z)",
      z.loc["DEU", "z_task_profile"] - z["z_task_profile"].median(), 0.10)
check("dualization gap (z minus median z)",
      z.loc["DEU", "z_dualization"] - z["z_dualization"].median(), 0.33)

# ── 5. Nearer and farther countries (Section 6.1) ───────────────────────────
# The paper compares distances on the two axes without printing them. Distance
# is Euclidean in (z task profile, z dualization) space.
print("\n5. Section 6.1: which countries are nearer on the two axes (z scores)")


def dist(a, b):
    return float(np.hypot(*(z.loc[a] - z.loc[b])))


for c, nearer, farther in [("ESP", ["DNK", "NOR"], ["ITA", "PRT"]),
                           ("SWE", ["LVA", "JPN"], ["FIN", "DNK", "NOR"])]:
    print(f"  ({c}: distance to " + ", ".join(f"{o} {dist(c, o):.2f}"
          for o in nearer + farther) + ")")
    for n in nearer:
        for f in farther:
            check_equal(f"{c} nearer to {n} than to {f}", dist(c, n) < dist(c, f), True)
same_cell = {c for c in z.index if typo.loc[c, "cluster"] == typo.loc["SWE", "cluster"]}
check_equal("SWE shares a cell with JPN and LVA", {"JPN", "LVA"} <= same_cell, True)
check_equal("and with no other Nordic country", same_cell & {"DNK", "FIN", "NOR"}, set())

# ── 6-9. EPL values and cells among the 29 typology countries ───────────────
t = typo.reset_index()          # 29 countries, 2019 values, revised EPL data

print("\n6. (EPRC + EPT) / 2, 2019 (paper: \"about 2.1\" for each)")
for c, expected in [("NLD", 2.06), ("EST", 2.11)]:
    v = (typo.loc[c, "eprc"] + typo.loc[c, "ept"]) / 2
    check(f"{c} (to 2 dp)", v, expected)
    check(f"{c} (to 1 dp)", v, 2.1, decimals=1)


def gap_rank(c):
    """Rank of a country's gap among the 29, 1 = largest."""
    return int(t["dualization_gap"].rank(ascending=False, method="min")[t["country_iso3"] == c].iloc[0])


print("\n7. Sweden among the 29 countries")
check_equal("rank of gap (1 = largest)", gap_rank("SWE"), 5)
check("gap", typo.loc["SWE", "dualization_gap"], 1.39)
check("EPRC", typo.loc["SWE", "eprc"], 2.54)
check("EPT", typo.loc["SWE", "ept"], 1.15)
med_eprc, med_ept = t["eprc"].median(), t["ept"].median()
print(f"  29-country medians: EPRC {med_eprc:.4f}, EPT {med_ept:.4f}")
check_equal("EPRC above the EPRC median", bool(typo.loc["SWE", "eprc"] > med_eprc), True)
check_equal("EPT below the EPT median", bool(typo.loc["SWE", "ept"] < med_ept), True)

print("\n8. Italy among the 29 countries")
check_equal("rank of gap (1 = largest)", gap_rank("ITA"), 13)
check("gap", typo.loc["ITA", "dualization_gap"], 0.90)


def cells(ties_high=True):
    """Cells as in 05_merge_typology.py; ties_high=False puts medians on the low side."""
    x, y = t["z_task_profile"], t["z_dualization"]
    if ties_high:
        comp, deep = x >= x.median(), y >= y.median()
    else:
        comp, deep = x > x.median(), y > y.median()
    return pd.Series(np.where(comp & ~deep, 1, np.where(comp & deep, 2,
                     np.where(~comp & ~deep, 3, 4))), index=t["country_iso3"])


assert (cells(True) == typo["cluster"]).all(), "cells do not reproduce script 05"

print("\n9. English-speaking countries (CAN, GBR, IRL, NZL, USA)")
anglo = ["CAN", "GBR", "IRL", "NZL", "USA"]
for label, ties_high, reported in [("in Cell 2, ties high", True, 4),
                                   ("in Cell 2, ties low", False, 3)]:
    c = cells(ties_high)[anglo]
    print(f"  ({label}: {', '.join(f'{k} {v}' for k, v in c.items())})")
    check_equal(label, int((c == 2).sum()), reported)
eprc_ex_us = typo.loc[[c for c in anglo if c != "USA"], "eprc"]
check("lowest EPRC, excluding the US", eprc_ex_us.min(), 1.02)
check("highest EPRC, excluding the US", eprc_ex_us.max(), 2.13)
print(f"  (lowest: {eprc_ex_us.idxmin()}, highest: {eprc_ex_us.idxmax()}; "
      f"US {typo.loc['USA', 'eprc']:.4f})")

# ── 10-11. Preferences by cell (RTM 2022 Statlinks) ─────────────────────────


def parse_rtm_sheet(ws, value_col, start_row, end_row):
    """Same parsing as scripts/07_descriptive.py and sensitivity_cutpoints.py."""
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

print("\n10. Section 5.2: redistribution, deep-gap cell minus narrow-gap cell "
      "(paper: \"between about two and seven percentage points\")")
diffs = []
for label, ties_high, (e21, e43) in [("ties high", True, (7.2, 1.8)),
                                     ("ties low", False, (3.4, 4.6))]:
    d = pd.DataFrame({"cell": cells(ties_high)})
    d["redist"], d["edu"] = d.index.map(redist), d.index.map(edu)
    m = d.dropna(subset=["redist", "edu"]).groupby("cell")["redist"].mean()
    print(f"  ({label}: cell means {', '.join(f'{k}: {v:.1f}' for k, v in m.items())})")
    check(f"Cell 2 - Cell 1, {label}", m[2] - m[1], e21, decimals=1)
    check(f"Cell 4 - Cell 3, {label}", m[4] - m[3], e43, decimals=1)
    diffs += [m[2] - m[1], m[4] - m[3]]
print(f"  Range of the four differences: {min(diffs):.1f} to {max(diffs):.1f}")
check_equal("all four between 1.5 and 7.5", all(1.5 <= x < 7.5 for x in diffs), True)

print("\n11. Cell 4 countries with RTM preference data")
cell4 = set(t.loc[t["cluster"] == 4, "country_iso3"])
with_both = {c for c in cell4 if c in redist and c in edu}
print(f"  (Cell 4: {', '.join(sorted(cell4))}; with redistribution data: "
      f"{', '.join(sorted(cell4 & set(redist)))}; with education data: "
      f"{', '.join(sorted(cell4 & set(edu)))})")
check_equal("with data", with_both, {"ISR", "ITA", "LVA", "PRT"})
check_equal("without data", cell4 - with_both, {"CZE", "JPN", "SWE"})

# ── 12. EPL Version 4, revised data ─────────────────────────────────────────
print("\n12. EPL Version 4 (revised data)")
v4 = rev[(rev["VERSION"] == "VERSION4") & rev["OBS_VALUE"].notna()]
check_equal("first year", int(v4["TIME_PERIOD"].min()), 2013)
check_equal("last year", int(v4["TIME_PERIOD"].max()), 2025)
isr = v4[v4["REF_AREA"] == "ISR"]
isr_measures_2025 = sorted(isr.loc[isr["TIME_PERIOD"] == 2025, "MEASURE"])
print(f"  (Israel's last year: {int(isr['TIME_PERIOD'].max())}; "
      f"measures with a 2025 value: {', '.join(isr_measures_2025) or 'none'})")
check_equal("Israel has a 2025 value", bool(isr_measures_2025), False)


def ept_2019(d):
    s = d[(d["VERSION"] == "VERSION4") & (d["MEASURE"] == "EPL_T") & (d["TIME_PERIOD"] == 2019)]
    return s.set_index("REF_AREA")["OBS_VALUE"]


e = pd.concat({"april": ept_2019(apr), "december": ept_2019(rev)}, axis=1).reindex(sorted(typology_29))
n_diff = int((~np.isclose(e["april"], e["december"], rtol=0, atol=1e-6)).sum())
print(f"  ({e.notna().all(axis=1).sum()} of the 29 have a 2019 EPT in both downloads)")
check_equal("29 countries whose 2019 EPT differs", n_diff, 29)

# ── 13. Countries in the AIOE validation ────────────────────────────────────
print("\n13. AIOE validation: Eurostat occupation data (committed 16 April 2026 values)")
emp = pd.concat([pd.read_csv(PROCESSED_DIR / "eurostat_emp_by_isco.csv"),
                 pd.read_csv(PROCESSED_DIR / "eurostat_emp_by_isco_gbr.csv")])
emp["country_iso3"] = emp["geo"].replace({"UK": "GB"}).map(ISO2_TO_ISO3)
check_equal("29 countries without data", typology_29 - set(emp["country_iso3"]),
            {"USA", "CAN", "JPN", "KOR", "NZL", "ISR", "CHL"})
uk_year = int(emp.loc[emp["country_iso3"] == "GBR", "year"].max())
check_equal("UK's latest year", uk_year, 2019)
check_equal("years before 2023", 2023 - uk_year, 4)

# ── 14. Correlation between the two axes (Section 5.1) ──────────────────────
print("\n14. Section 5.1: correlation between the two axes (typology_positions.csv)")
pos = pd.read_csv(PROCESSED_DIR / "typology_positions.csv")
r_axes, p_axes = stats.pearsonr(pos["task_profile_pc1"], pos["dualization_gap"])
check("r", r_axes, 0.19)
check("p", p_axes, 0.33)
check_equal("N", len(pos), 29)

print(f"\n{sum(results)} of {len(results)} checks match; "
      f"{len(results) - sum(results)} mismatch(es).")
