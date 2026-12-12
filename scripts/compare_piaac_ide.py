"""
Compare the PIAAC International Data Explorer export with the public-use files

The Netherlands' Cycle 2 public-use file has not been released, so script 02
takes the Dutch Cycle 2 means from an export of the OECD PIAAC International
Data Explorer (IDE). This script checks that the same export reproduces, at
full precision, the means script 02 computes from the public-use files for
every other country, and prints the Dutch values.

Export: PIAAC Cycle 2, ages 16-65, grouping "All adults", every jurisdiction,
statistic "Average", for ICTWORKC2 (Index of use of ICT skills at work),
NUMWORKC2 (Index of use of numeracy skills at work) and READWORK (Index of use
of reading skills at work; READWORKC2_T1 in the public-use files). Accessed
2026-11-23 at https://piaacdataexplorer.oecd.org/ide/idepiaac/ and saved
unedited (Excel). In Cycle 2 the IDE has data for ICT and numeracy only under
ICTWORKC2 and NUMWORKC2; ICTWORK and NUMWORK are marked "no data".

Inputs
------
- data/raw/piaac_ide_cycle2_workuse_accessed_2026-11-23.xls
- data/processed/task_profile.csv  (script 02)

Output
------
Printed only. Exits with an error if any country differs by more than 1e-6.
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import pandas as pd

from utils import PROCESSED_DIR, read_ide_export

TOL = 1e-6
COLS = ["ict_use_work", "numeracy_use_work", "reading_use_work"]

ide = read_ide_export()
repo = pd.read_csv(PROCESSED_DIR / "task_profile.csv").set_index("country_iso3")
puf = repo[repo["source"] == "PUF"]

missing = sorted(set(puf.index) - set(ide.index))
both = puf.index.intersection(ide.index)
diff = ide.loc[both, COLS] - puf.loc[both, COLS]
print(f"IDE export: {len(ide)} countries with values. Repo countries from the "
      f"public-use files: {len(puf)}; compared: {len(both)}; no IDE value: {', '.join(missing) or 'none'}")
print("Largest absolute difference: " + ", ".join(
    f"{c.split('_')[0]} {diff[c].abs().max():.2e}" for c in COLS))
print("\nPer country (IDE minus repo):")
for c in sorted(both):
    print(f"  {c}: " + ", ".join(f"{k.split('_')[0]} {diff.loc[c, k]:+.2e}" for k in COLS))

n = ide.loc["NLD"]
print("\nNetherlands, IDE Cycle 2 (all digits as exported):")
print(f"  ICT      {n['ict_use_work']!r}")
print(f"  reading  {n['reading_use_work']!r}")
print(f"  numeracy {n['numeracy_use_work']!r}")
print(f"Netherlands in task_profile.csv (source: {repo.loc['NLD', 'source']}): "
      + ", ".join(f"{k.split('_')[0]} {repo.loc['NLD', k]!r}" for k in COLS))

bad = diff[(diff.abs() > TOL).any(axis=1)]
if missing or len(bad):
    sys.exit(f"FAIL: differences above {TOL:g} for {', '.join(bad.index)}; missing {missing}")
print(f"\nPASS: all {len(both)} countries match within {TOL:g}.")
