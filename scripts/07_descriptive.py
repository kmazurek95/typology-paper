"""
Script 07: Descriptive Figures (Figures 1 and 2 of the paper)

Figure 1, typology scatter (figure1_medians): countries on the two axes in z
units, coloured by cell, with Germany marked as the diagnostic case. The dashed
lines are drawn at the sample median of each axis, i.e. the actual cell
boundaries used by script 05 (ties on the high side, >=). The script checks that
every point lies in the quadrant matching its colour and fails if not. Legend
below the axes.

Figure 2, preferences by cell (figure2_se): redistribution support (RTM 2022
Statlinks sheet g3-5) and education-spending support (sheet g3-7). Bars are
cell means across countries; error bars are +/- 1 SE (SD across countries /
sqrt(n)); dots are countries; n per cell under the labels. y axis 0-100.

Two diagnostic variants are available on request but not drawn by default:
figure1_zero (lines at z = 0, the sample mean) and figure2_dots (no error
bars), e.g. `python scripts/07_descriptive.py figure1_zero figure2_dots`.

Inputs
------
- data/processed/typology_positions.csv
- data/raw/2022_RTM.xlsx  (sheets g3-5, g3-7)

Output
------
- figures/figure1_medians.png, .pdf   (Figure 1)
- figures/figure2_se.png, .pdf        (Figure 2)
PNG at 300 dpi. Also prints the countries lying between the mean line and the
median line on each axis, and the cell means with their SEs.
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

from utils import (
    PROCESSED_DIR, RAW_DIR, FIGURES_DIR,
    CLUSTER_COLORS,
    NAME_TO_ISO3, setup_plot_style,
)

setup_plot_style()

OUT_FIG = FIGURES_DIR
PAPER_FIGURES = {"figure1_medians", "figure2_se"}


# Optional: pass figure stems on the command line to draw only those, including
# the two diagnostic variants. No args = the two figures used in the paper.
ONLY = set(sys.argv[1:])


def want(stem):
    return stem in ONLY if ONLY else stem in PAPER_FIGURES


def save(fig, stem):
    fig.savefig(OUT_FIG / f"{stem}.png", dpi=300)
    fig.savefig(OUT_FIG / f"{stem}.pdf")
    print(f"Saved {OUT_FIG / stem}.png / .pdf")


# ── 1. Load typology positions ───────────────────────────────────────────────
typo = pd.read_csv(PROCESSED_DIR / "typology_positions.csv")
print(f"Typology: {len(typo)} countries.\n")

# Cell boundaries in z units. z is a positive linear transform of the raw axis,
# so the median of z is the z of the raw median used by script 05 (>= rule).
MED_ZX = typo["z_task_profile"].median()
MED_ZY = typo["z_dualization"].median()
print(f"Median z (task profile): {MED_ZX:.6f}")
print(f"Median z (dualization):  {MED_ZY:.6f}")


def expected_cell(zx, zy):
    comp, deep = zx >= MED_ZX, zy >= MED_ZY
    return 1 if comp and not deep else 2 if comp and deep else 3 if not comp and not deep else 4


# Fail loudly if any colour does not match its quadrant under the median lines
bad = [(r.country_iso3, int(r.cluster), expected_cell(r.z_task_profile, r.z_dualization))
       for r in typo.itertuples() if expected_cell(r.z_task_profile, r.z_dualization) != int(r.cluster)]
if bad:
    raise AssertionError(f"Points outside the quadrant matching their colour: {bad}")
print("Check passed: every point lies in the median-line quadrant matching its colour.")

# Countries between the mean line (z = 0) and the median line
for col, med, name in [("z_task_profile", MED_ZX, "task-profile"), ("z_dualization", MED_ZY, "dualization")]:
    lo, hi = min(0.0, med), max(0.0, med)
    between = typo[(typo[col] >= lo) & (typo[col] <= hi)]
    on_median = typo[np.isclose(typo[col], med)]
    print(f"\n{name} axis: mean line z=0, median line z={med:.4f}")
    print(f"  on the median line: {', '.join(on_median.country_iso3) or 'none'}")
    print("  between the lines (inclusive): "
          + (", ".join(f"{r.country_iso3} (z={getattr(r, col):.4f})" for r in between.itertuples()) or "none"))
    # who would look misplaced if the lines were drawn at 0
    wrong = [r.country_iso3 for r in typo.itertuples()
             if (getattr(r, col) >= 0) != (getattr(r, col) >= med)]
    print(f"  points on the other side of z=0 than of the median: {', '.join(wrong) or 'none'}")


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 1: TYPOLOGY SCATTER PLOT
# ══════════════════════════════════════════════════════════════════════════════

MANUAL_OFFSETS = {
    # ESP and FRA sit almost on top of each other; their labels go to the right,
    # ESP above and FRA below.
    "ESP": (12, 6), "FRA": (12, -8),
    "ITA": (-12, -10), "HUN": (-12, 5), "SVK": (-12, -10), "CHL": (12, -8),
    "LTU": (12, -10), "KOR": (0, -12), "AUT": (-12, 6), "POL": (12, 5),
    "LVA": (12, 5), "SWE": (12, 5), "IRL": (0, 6), "CAN": (12, -8),
    "NLD": (0, 6), "GBR": (12, 5), "ISR": (-12, 5), "CZE": (-12, 5),
}
CLUSTER_LEGEND = {1: "Compl. + Narrow gap", 2: "Compl. + Deep gap",
                  3: "Displ. + Narrow gap", 4: "Displ. + Deep gap"}


def figure1(line_x, line_y, line_label, stem):
    fig, ax = plt.subplots(figsize=(9, 8.2))
    ax.axhline(line_y, color="grey", linewidth=0.8, linestyle="--", alpha=0.6, zorder=1)
    ax.axvline(line_x, color="grey", linewidth=0.8, linestyle="--", alpha=0.6, zorder=1)

    for _, row in typo.iterrows():
        c = int(row["cluster"])
        marker = "D" if row["diagnostic_case"] else "o"
        size = 80 if row["diagnostic_case"] else 55
        ax.scatter(row["z_task_profile"], row["z_dualization"], c=CLUSTER_COLORS[c],
                   marker=marker, s=size, edgecolors="white", linewidths=0.5, zorder=3)
        weight = "bold" if row["diagnostic_case"] else "normal"
        iso3 = row["country_iso3"]
        dx, dy = MANUAL_OFFSETS.get(iso3, (0, 6))
        ha = "left" if dx > 0 else ("right" if dx < 0 else "center")
        ax.annotate(
            iso3, (row["z_task_profile"], row["z_dualization"]),
            fontsize=7.5, fontweight=weight, ha=ha, va="center",
            xytext=(dx, dy), textcoords="offset points", zorder=4,
            arrowprops=dict(arrowstyle="-", color="grey", lw=0.3, alpha=0.3, shrinkA=0, shrinkB=3)
            if iso3 in MANUAL_OFFSETS and (abs(dx) > 10 or abs(dy) > 10) else None,
        )

    y_vals = typo["z_dualization"].values
    x_vals = typo["z_task_profile"].values
    ax.set_ylim(y_vals.min() - 0.6, y_vals.max() + 0.6)
    ax.set_xlim(x_vals.min() - 0.5, x_vals.max() + 0.5)

    pad = 0.15
    xmin, xmax = ax.get_xlim()
    ymin, ymax = ax.get_ylim()
    corners = [
        (xmax - pad, ymin + pad, CLUSTER_LEGEND[1], "right", "bottom", CLUSTER_COLORS[1]),
        (xmax - pad, ymax - pad, CLUSTER_LEGEND[2], "right", "top", CLUSTER_COLORS[2]),
        (xmin + pad, ymin + pad, CLUSTER_LEGEND[3], "left", "bottom", CLUSTER_COLORS[3]),
        (xmin + pad, ymax - pad, CLUSTER_LEGEND[4], "left", "top", CLUSTER_COLORS[4]),
    ]
    for cx, cy, label, ha, va, color in corners:
        ax.text(cx, cy, label, fontsize=8.5, fontstyle="italic", color=color,
                ha=ha, va=va, alpha=0.9)

    ax.set_xlabel("Task-Profile Composition (z)\n(Displacement  ←  →  Complementarity)")
    ax.set_ylabel("Dualization Gap (z)\n(Narrow  ←  →  Deep)")

    handles = [mpatches.Patch(color=CLUSTER_COLORS[c], label=CLUSTER_LEGEND[c]) for c in [1, 2, 3, 4]]
    handles.append(plt.Line2D([0], [0], marker="D", color="grey", linestyle="None",
                              markersize=6, label="Germany (diagnostic)"))
    handles.append(plt.Line2D([0], [0], color="grey", linestyle="--", linewidth=0.8,
                              label=line_label))
    # Legend below the axes: never covers a corner label or a point
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.17),
              ncol=3, frameon=False)
    save(fig, stem)
    plt.close(fig)


if want("figure1_medians"):
    figure1(MED_ZX, MED_ZY, "Sample median (cell boundary)", "figure1_medians")
if want("figure1_zero"):
    figure1(0.0, 0.0, "Sample mean (z = 0)", "figure1_zero")


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 2: PREFERENCE BY CELL
# ══════════════════════════════════════════════════════════════════════════════
from openpyxl import load_workbook

wb = load_workbook(RAW_DIR / "2022_RTM.xlsx", data_only=True)


def parse_rtm_sheet(ws, value_col, start_row, end_row):
    """Extract country-name → value from an RTM statlinks sheet."""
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


redist_data = parse_rtm_sheet(wb["g3-5"], value_col=2, start_row=25, end_row=53)
eduspend_data = parse_rtm_sheet(wb["g3-7"], value_col=6, start_row=36, end_row=62)

pref = typo[["country_iso3", "cluster", "cluster_label"]].copy()
pref["redist_pct"] = pref["country_iso3"].map(redist_data)
pref["eduspend_pct"] = pref["country_iso3"].map(eduspend_data)
pref_valid = pref.dropna(subset=["redist_pct", "eduspend_pct"])
print(f"\nCountries with both preference measures: {len(pref_valid)}")

clusters_order = [1, 2, 3, 4]
base_names = ["Compl. +\nNarrow", "Compl. +\nDeep", "Displ. +\nNarrow", "Displ. +\nDeep"]
x = np.arange(len(clusters_order))
width = 0.35

stats = {}
for c in clusters_order:
    grp = pref_valid[pref_valid["cluster"] == c]
    n = len(grp)
    stats[c] = dict(
        n=n,
        r_mean=grp["redist_pct"].mean(), r_se=grp["redist_pct"].std(ddof=1) / np.sqrt(n),
        e_mean=grp["eduspend_pct"].mean(), e_se=grp["eduspend_pct"].std(ddof=1) / np.sqrt(n),
        r_pts=grp["redist_pct"].tolist(), e_pts=grp["eduspend_pct"].tolist(),
    )
    print(f"  Cell {c}: n={n}  redist {stats[c]['r_mean']:.2f} (SE {stats[c]['r_se']:.2f})  "
          f"edu {stats[c]['e_mean']:.2f} (SE {stats[c]['e_se']:.2f})")


def figure2(with_se, stem):
    fig, ax = plt.subplots(figsize=(9, 5.8))
    r_means = [stats[c]["r_mean"] for c in clusters_order]
    e_means = [stats[c]["e_mean"] for c in clusters_order]
    err_kw = dict(ecolor="black", elinewidth=1, capsize=4, capthick=1)
    ax.bar(x - width / 2, r_means, width, label="Redistribution\n(tax the rich more)",
           color="#2166ac", alpha=0.8, edgecolor="white",
           yerr=[stats[c]["r_se"] for c in clusters_order] if with_se else None,
           error_kw=err_kw if with_se else None)
    ax.bar(x + width / 2, e_means, width, label="Education spending\n(spend more on education)",
           color="#b2182b", alpha=0.8, edgecolor="white",
           yerr=[stats[c]["e_se"] for c in clusters_order] if with_se else None,
           error_kw=err_kw if with_se else None)
    for i, c in enumerate(clusters_order):
        for v in stats[c]["r_pts"]:
            ax.scatter(i - width / 2, v, color="#2166ac", s=18, alpha=0.6,
                       edgecolors="white", linewidths=0.3, zorder=5)
        for v in stats[c]["e_pts"]:
            ax.scatter(i + width / 2, v, color="#b2182b", s=18, alpha=0.6,
                       edgecolors="white", linewidths=0.3, zorder=5)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{nm}\n(n = {stats[c]['n']})" for nm, c in zip(base_names, clusters_order)])
    ax.set_ylabel("% of respondents (country-level)")
    ax.legend(loc="upper right", frameon=True, framealpha=0.9, edgecolor="lightgrey")
    ax.set_ylim(0, 100)
    save(fig, stem)
    plt.close(fig)


if want("figure2_se"):
    figure2(True, "figure2_se")
if want("figure2_dots"):
    figure2(False, "figure2_dots")

print("\nDone.")
