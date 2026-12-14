"""
Axis 1 PCA fitted on the 29 typology countries (Appendix A.2)

Script 02 fits the PCA on all 31 countries with PIAAC data, including Croatia
and Singapore, which are not in the typology. Appendix A.2 of the paper
states: "Fitting it on the 29 countries in the typology gives the same rounded
values and moves no country to another cell."

This script refits PC1 on the 29 countries with the same steps as script 02
(country means standardised with the population SD; one component; oriented so
that ICT loads positively), then compares loadings, variance explained, the
PC1 scores and the cells (median split, ties high, as in script 05). It
asserts the claim.

Inputs
------
- data/processed/task_profile.csv        (script 02)
- data/processed/typology_positions.csv  (script 05)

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
from scipy import stats
from sklearn.decomposition import PCA

from utils import PROCESSED_DIR

SKILLS = ["ict_use_work", "numeracy_use_work", "reading_use_work"]


def fit_pc1(frame):
    X = frame[SKILLS].values
    Xz = (X - X.mean(axis=0)) / X.std(axis=0)
    pca = PCA(n_components=1)
    pc1 = pca.fit_transform(Xz).ravel()
    load = pca.components_[0]
    if load[0] < 0:
        pc1, load = -pc1, -load
    return pc1, load, pca.explained_variance_ratio_[0]


task = pd.read_csv(PROCESSED_DIR / "task_profile.csv")
typo = pd.read_csv(PROCESSED_DIR / "typology_positions.csv")

pc31, load31, var31 = fit_pc1(task)
assert np.allclose(pc31, task["task_profile_pc1"]), "31-country fit does not reproduce script 02"

sub = task[task["country_iso3"].isin(typo["country_iso3"])].reset_index(drop=True)
assert len(sub) == 29
pc29, load29, var29 = fit_pc1(sub)
sub["pc1_29"] = pc29

print(f"Fitted on 31 countries: loadings ICT {load31[0]:.3f}, NUM {load31[1]:.3f}, "
      f"READ {load31[2]:.3f}; variance {var31:.1%}")
print(f"Fitted on 29 countries: loadings ICT {load29[0]:.3f}, NUM {load29[1]:.3f}, "
      f"READ {load29[2]:.3f}; variance {var29:.1%}")

m = typo.merge(sub[["country_iso3", "pc1_29"]], on="country_iso3")
r = stats.pearsonr(m["task_profile_pc1"], m["pc1_29"])[0]
print(f"Correlation of the two PC1 scores across the 29 countries: r = {r:.5f}")

comp = m["pc1_29"] >= m["pc1_29"].median()
deep = m["dualization_gap"]
deep = deep >= deep.median()
cell29 = np.where(comp & ~deep, 1, np.where(comp & deep, 2, np.where(~comp & ~deep, 3, 4)))
changed = m.loc[cell29 != m["cluster"], "country_iso3"].tolist()
print(f"Countries changing cell: {', '.join(changed) or 'none'}")

same_rounded = (np.round(load29, 2) == np.round(load31, 2)).all() and round(var29, 2) == round(var31, 2)
assert same_rounded, "rounded loadings or variance differ"
assert not changed, "a country changes cell"
print("Claim holds: same rounded loadings (2 dp) and variance (whole %), no change of cell.")
