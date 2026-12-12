"""
Appendix table: every country's scores on both axes, and its cell

Writes one row per typology country (29) with:
- Axis 1: task_profile_pc1 (raw PC1, script 02) and z_task_profile
- Axis 2: eprc, ept, dualization_gap (EPRC - EPT, raw) and z_dualization
- cell (1-4) and cell_description; on_task_median / on_dualization_median
  flag the two countries that sit exactly on a median (see script 05)
- piaac_source (PUF = Cycle 2 public-use file; for the Netherlands, the PIAAC
  International Data Explorer export, see script 02) and epl_year

Sorted by cell, then by country name. Values are unrounded; round for print.

Inputs
------
- data/processed/typology_positions.csv  (script 05)
- data/processed/task_profile.csv        (script 02; source column)

Output
------
- data/processed/appendix_country_scores.csv
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np
import pandas as pd

from utils import PROCESSED_DIR, CLUSTER_LABELS

typo = pd.read_csv(PROCESSED_DIR / "typology_positions.csv")
source = pd.read_csv(PROCESSED_DIR / "task_profile.csv").set_index("country_iso3")["source"]

out = pd.DataFrame({
    "country_iso3": typo["country_iso3"],
    "country_name": typo["country_name"],
    "task_profile_pc1": typo["task_profile_pc1"],
    "z_task_profile": typo["z_task_profile"],
    "eprc": typo["eprc"],
    "ept": typo["ept"],
    "dualization_gap": typo["dualization_gap"],
    "z_dualization": typo["z_dualization"],
    "cell": typo["cluster"],
    "cell_description": typo["cluster"].map(CLUSTER_LABELS),
    "on_task_median": np.isclose(typo["task_profile_pc1"], typo["task_profile_pc1"].median()),
    "on_dualization_median": np.isclose(typo["dualization_gap"], typo["dualization_gap"].median()),
    "piaac_source": typo["country_iso3"].map(source),
    "epl_year": typo["year"],
})
assert len(out) == 29 and out.notna().all().all()
assert np.allclose(out["dualization_gap"], out["eprc"] - out["ept"], atol=1e-6)
out = out.sort_values(["cell", "country_name"]).reset_index(drop=True)

path = PROCESSED_DIR / "appendix_country_scores.csv"
out.to_csv(path, index=False)
print(out.round(3).to_string(index=False))
print(f"\nSaved {path} ({len(out)} countries)")
