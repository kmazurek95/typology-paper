"""
Cross-cycle check: do the Netherlands' Cycle 1 values give the same cells?

The Dutch Axis 1 inputs are Cycle 2 means from the PIAAC International Data
Explorer (script 02). Earlier versions of the pipeline used Cycle 1 means
(ICTWORK, NUMWORK, READWORK from prgnldp1.csv), which are not on the Cycle 2
scale for ICT and numeracy. This script swaps the Cycle 1 values back in,
refits the PCA on the 31 countries exactly as script 02 does, re-splits the
29 typology countries at the medians as script 05 does (ties high), and
compares. It asserts that no country changes cell.

Inputs
------
- data/processed/task_profile.csv            (script 02)
- data/processed/task_profile_nld_cycle1.csv (script 02)
- data/processed/typology_positions.csv      (script 05)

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
from sklearn.decomposition import PCA

from utils import PROCESSED_DIR

SK = ["ict_use_work", "numeracy_use_work", "reading_use_work"]


def fit_pc1(frame):
    X = frame[SK].values
    Xz = (X - X.mean(axis=0)) / X.std(axis=0)
    pca = PCA(n_components=1)
    pc1 = pca.fit_transform(Xz).ravel()
    load = pca.components_[0]
    if load[0] < 0:
        pc1, load = -pc1, -load
    return pd.Series(pc1, index=frame["country_iso3"].values), load, pca.explained_variance_ratio_[0]


def cells(x, y):
    comp, deep = x >= x.median(), y >= y.median()
    return pd.Series(np.where(comp & ~deep, 1, np.where(comp & deep, 2,
                     np.where(~comp & ~deep, 3, 4))), index=x.index)


task = pd.read_csv(PROCESSED_DIR / "task_profile.csv")
c1 = pd.read_csv(PROCESSED_DIR / "task_profile_nld_cycle1.csv").set_index("country_iso3")
typo = pd.read_csv(PROCESSED_DIR / "typology_positions.csv").set_index("country_iso3")
gap = typo["dualization_gap"]

pc2, load2, var2 = fit_pc1(task)
assert np.allclose(pc2[typo.index], typo["task_profile_pc1"]), "does not reproduce script 02/05"
alt = task.copy()
alt.loc[alt["country_iso3"] == "NLD", SK] = c1.loc["NLD", SK].values
pc1_, load1, var1 = fit_pc1(alt)

print("Netherlands inputs (ICT, numeracy, reading):")
print("  Cycle 2 (used): " + ", ".join(f"{v:.4f}" for v in task.set_index("country_iso3").loc["NLD", SK]))
print("  Cycle 1:        " + ", ".join(f"{v:.4f}" for v in c1.loc["NLD", SK]))
print(f"PCA with Cycle 2 NLD: loadings {np.round(load2, 3)}, variance {var2:.2%}")
print(f"PCA with Cycle 1 NLD: loadings {np.round(load1, 3)}, variance {var1:.2%}")

x2, x1 = pc2[typo.index], pc1_[typo.index]
cell2, cell1 = cells(x2, gap), cells(x1, gap)
assert (cell2 == typo["cluster"]).all()
z = lambda s: (s - s.mean()) / s.std()
for lab, x in [("Cycle 2", x2), ("Cycle 1", x1)]:
    zx = z(x)
    print(f"NLD with {lab}: PC1 {x['NLD']:.4f}; z {zx['NLD']:.4f}; "
          f"{zx['NLD'] - zx.median():+.4f} SD from the task median; cell {cells(x, gap)['NLD']}")
print(f"Largest change in any other country's z_task_profile: "
      f"{(z(x2) - z(x1)).drop('NLD').abs().max():.4f}")
changed = cell2.index[cell2 != cell1].tolist()
print(f"Countries whose cell differs: {', '.join(changed) or 'none'}")
assert not changed, "the Cycle 1 values change a cell"
print("PASS: the Netherlands' Cycle 1 values give the same cells for all 29 countries.")
