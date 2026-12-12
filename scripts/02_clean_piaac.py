"""
Script 02: Task Profile (Axis 1 -- Displacement vs. Complementarity)

Computes country-level means of three PIAAC Cycle 2 skill-use-at-work indices
(ICTWORKC2, NUMWORKC2, READWORKC2_T1) from the Public Use Files, weighted with
the final sampling weight SPFWT0, and derives the Axis 1 measure from them.
Each index is averaged over the respondents who have a value for it, so the
ICT mean covers people who use a computer at work.

The Netherlands: its Cycle 2 Public Use File has not been released, so its
Cycle 2 means are read from an unedited export of the OECD PIAAC International
Data Explorer (data/raw/piaac_ide_cycle2_workuse_accessed_2026-11-23.xls; see
utils.read_ide_export). For the other 30 countries the export reproduces the
means computed here to within 4e-8 (scripts/compare_piaac_ide.py). Earlier
versions took the Dutch values from the Cycle 1 file (ICTWORK, NUMWORK, READWORK);
only the reading index is linked across cycles, so those were not on the
Cycle 2 scale. The Cycle 1 means are still computed and saved to
data/processed/task_profile_nld_cycle1.csv, and scripts/check_nld_cycle1.py
shows that they give the same cells.

Axis 1 measure: task_profile_pc1, the first principal component of the three
country means, each standardised (population SD) across the 31 countries
processed here. PC1 is oriented so that ICT use loads positively; higher values
mean more complex cognitive task use, read in the paper as complementarity-
leaning. Script 05 uses this column; loadings and variance explained are
printed below (0.516 / 0.622 / 0.590, 73.6% on the committed data).

task_profile_ratio is still written for reference but is NOT the Axis 1
measure. It was the original candidate,

    task_profile_ratio = ict_use_work / (numeracy_use_work + reading_use_work)

and was dropped because it does not track the construct: on the committed data
it correlates r = -0.33 with PC1 (p = 0.08, N = 29) and r = -0.53 with
country-level Felten AIOE (p = 0.01, N = 21; see script 03b), i.e. countries
with more ICT use relative to reading and numeracy use have LOWER occupational
AI exposure. PC1 correlates r = +0.71 with the same AIOE values.

Inputs
------
- data/raw/prg*p2.csv   (Cycle 2 PUFs, semicolon-delimited)
- data/raw/piaac_ide_cycle2_workuse_accessed_2026-11-23.xls (Netherlands, Cycle 2)
- data/raw/prgnldp1.csv (Cycle 1 PUF for the Netherlands; cross-cycle check only)

Output
------
- data/processed/task_profile.csv
- data/processed/task_profile_nld_cycle1.csv
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import glob
import warnings

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

from utils import (RAW_DIR, PROCESSED_DIR, CNTRYID_TO_ISO3, ISO3_TO_NAME,
                   read_ide_export, IDE_ACCESSED)

warnings.filterwarnings("ignore", category=pd.errors.DtypeWarning)

# ── Variable names by cycle ──────────────────────────────────────────────────
C2_VARS = {
    "ict": "ICTWORKC2",
    "num": "NUMWORKC2",
    "read": "READWORKC2_T1",
}
C1_VARS = {
    "ict": "ICTWORK",
    "num": "NUMWORK",
    "read": "READWORK",
}
WEIGHT = "SPFWT0"

# ── Identify PUF files ──────────────────────────────────────────────────────
cycle2_files = sorted(glob.glob(str(RAW_DIR / "prg*p2.csv")))
cycle1_files = sorted(glob.glob(str(RAW_DIR / "prg*p1.csv")))

print(f"Found {len(cycle2_files)} Cycle 2 files, {len(cycle1_files)} Cycle 1 files.\n")

# Stop here if any public-use file is missing
CYCLE2_CODES = ("aut bel can che chl cze deu dnk esp est fin fra gbr hrv hun irl isr ita "
                "jpn kor ltu lva nor nzl pol prt sgp svk swe usa").split()
expected = [f"prg{c}p2.csv" for c in CYCLE2_CODES] + ["prgnldp1.csv"]
missing = [f for f in expected if not (RAW_DIR / f).exists()]
if missing:
    sys.exit(f"{len(missing)} PIAAC public-use file(s) missing from {RAW_DIR}:\n"
             f"  {', '.join(missing)}\n"
             'See "Data to be manually downloaded" in README.md for where to get them.')

# ── Process each file ───────────────────────────────────────────────────────
records = []

for fpath in cycle2_files + cycle1_files:
    fname = fpath.split("\\")[-1].split("/")[-1]
    is_cycle1 = fname.endswith("p1.csv")
    var_map = C1_VARS if is_cycle1 else C2_VARS
    cycle = 1 if is_cycle1 else 2

    # Read only needed columns (Cycle 1 uses comma delimiter, Cycle 2 uses semicolon)
    needed = ["CNTRYID", WEIGHT] + list(var_map.values())
    sep = "," if is_cycle1 else ";"
    try:
        df = pd.read_csv(fpath, sep=sep, usecols=needed, low_memory=False)
    except ValueError:
        print(f"  WARNING: {fname} -- missing expected columns, skipping.")
        continue

    # Convert to numeric
    for col in list(var_map.values()) + [WEIGHT]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Drop rows where weight is zero/missing or all skill vars are missing
    df = df[df[WEIGHT] > 0].copy()
    skill_cols = list(var_map.values())
    df = df.dropna(subset=skill_cols, how="all")

    # Compute weighted means per country (files are single-country but be safe)
    for cntryid, grp in df.groupby("CNTRYID"):
        iso3 = CNTRYID_TO_ISO3.get(int(cntryid))
        if iso3 is None:
            continue
        w = grp[WEIGHT].values
        means = {}
        for key, col in var_map.items():
            valid = grp[[col, WEIGHT]].dropna()
            if len(valid) > 0:
                means[key] = np.average(valid[col], weights=valid[WEIGHT])
            else:
                means[key] = np.nan

        records.append({
            "country_iso3": iso3,
            "ict_use_work": means["ict"],
            "numeracy_use_work": means["num"],
            "reading_use_work": means["read"],
            "n_respondents": len(grp),
            "cycle": cycle,
        })
        print(f"  {fname}: {iso3} (n={len(grp)}, cycle={cycle}) -- "
              f"ICT={means['ict']:.3f}, NUM={means['num']:.3f}, "
              f"READ={means['read']:.3f}")

# ── Assemble DataFrame ──────────────────────────────────────────────────────
out = pd.DataFrame(records)
out["source"] = "PUF"

# Cycle 1 (Netherlands): kept only for the cross-cycle check
c1 = out[out["cycle"] == 1].copy()
assert list(c1["country_iso3"]) == ["NLD"], "expected one Cycle 1 file, the Netherlands"
c1.to_csv(PROCESSED_DIR / "task_profile_nld_cycle1.csv", index=False)
out = out[out["cycle"] == 2].copy()

# Netherlands, Cycle 2: from the PIAAC International Data Explorer export
assert "NLD" not in set(out["country_iso3"])
nld = read_ide_export().loc["NLD"]
out = pd.concat([out, pd.DataFrame([{
    "country_iso3": "NLD",
    "ict_use_work": nld["ict_use_work"],
    "numeracy_use_work": nld["numeracy_use_work"],
    "reading_use_work": nld["reading_use_work"],
    "n_respondents": np.nan,          # not given by the Data Explorer
    "cycle": 2,
    "source": f"IDE export {IDE_ACCESSED}",
}])], ignore_index=True)
print(f"  NLD: Cycle 2 means from the Data Explorer export -- "
      f"ICT={nld['ict_use_work']:.3f}, NUM={nld['numeracy_use_work']:.3f}, "
      f"READ={nld['reading_use_work']:.3f} "
      f"(Cycle 1 file: ICT={c1['ict_use_work'].iloc[0]:.3f}, "
      f"NUM={c1['numeracy_use_work'].iloc[0]:.3f}, READ={c1['reading_use_work'].iloc[0]:.3f})")
out["country_name"] = out["country_iso3"].map(ISO3_TO_NAME)

# ── Compute task-profile ratio ───────────────────────────────────────────────
out["task_profile_ratio"] = (
    out["ict_use_work"]
    / (out["numeracy_use_work"] + out["reading_use_work"])
)

# ── PCA: the Axis 1 measure ─────────────────────────────────────────────────
skill_cols = ["ict_use_work", "numeracy_use_work", "reading_use_work"]
valid_mask = out[skill_cols].notna().all(axis=1)
if valid_mask.sum() >= 3:
    X = out.loc[valid_mask, skill_cols].values
    X_z = (X - X.mean(axis=0)) / X.std(axis=0)
    pca = PCA(n_components=1)
    pc1 = pca.fit_transform(X_z).ravel()
    # Orient so higher = more complementarity (higher ICT loading)
    if pca.components_[0, 0] < 0:
        pc1 = -pc1
    out.loc[valid_mask, "task_profile_pc1"] = pc1
    print(f"\nPCA loadings: ICT={pca.components_[0,0]:.3f}, "
          f"NUM={pca.components_[0,1]:.3f}, READ={pca.components_[0,2]:.3f}")
    print(f"Variance explained: {pca.explained_variance_ratio_[0]:.1%}")

# ── Flag Cycle 1 countries ───────────────────────────────────────────────────
out["cycle1_flag"] = out["cycle"] == 1

# ── Validate ─────────────────────────────────────────────────────────────────
print(f"\nTask profile computed for {len(out)} countries.\n")
out_sorted = out.sort_values("task_profile_ratio", ascending=False)
print(out_sorted[["country_iso3", "country_name", "ict_use_work",
                   "numeracy_use_work", "reading_use_work",
                   "task_profile_ratio"]].to_string(index=False))

nordic = out[out["country_iso3"].isin(["DNK", "SWE", "NOR", "FIN"])]
southern = out[out["country_iso3"].isin(["ESP", "ITA", "PRT"])]
print(f"\nNordic mean ratio:    {nordic['task_profile_ratio'].mean():.4f}")
print(f"Southern mean ratio:  {southern['task_profile_ratio'].mean():.4f}")

# ── Save ─────────────────────────────────────────────────────────────────────
out_cols = ["country_iso3", "country_name", "ict_use_work", "numeracy_use_work",
            "reading_use_work", "task_profile_ratio", "task_profile_pc1",
            "n_respondents", "cycle", "cycle1_flag", "source"]
out[out_cols].to_csv(PROCESSED_DIR / "task_profile.csv", index=False)
print(f"\nSaved to {PROCESSED_DIR / 'task_profile.csv'}")
