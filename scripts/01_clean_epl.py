"""
Script 01: EPL Gap Computation (Axis 2 — Dualization)

Computes dualization_gap = EPRC - EPT for each country using OECD EPL data.

The OECD files code EPRC as MEASURE='EPL_OV' (descriptive label:
"Individual and collective dismissals (regular contracts)") and EPT as
MEASURE='EPL_T' ("Temporary contracts"). Both are Version 4.

Two settings choose the data, and both can be changed on the command line:
- EPL_SOURCE: "2026-12" (default) is the OECD's revised data, downloaded on
  4 December 2026; "2026-04" is the April 2026 download, from before the revision.
- EPL_YEAR: the year of the values, 2019 by default.
To reproduce the April results, run this script with --source 2026-04 and then
run the rest of the pipeline.

Also adds Eurostat temporary employment (% of total employment) as `temp_share`.
Script 05 copies that column to typology_positions.csv; no script calculates with it.

Inputs
------
- data/raw/oecd_epl_DSD_EPL-DF_EPL_all-versions_all-years_downloaded_2026-12-04.csv
- data/raw/oecd_epl_v4.csv           (only with --source 2026-04)
- data/raw/estat_lfsi_pt_a_en.csv    (Eurostat temp share)

Output
------
- data/processed/epl_gap.csv
"""

import argparse
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd
from utils import RAW_DIR, PROCESSED_DIR, ISO2_TO_ISO3, EPL_FILES, read_epl_gap

# ── Settings ────────────────────────────────────────────────────────────────
EPL_SOURCE = "2026-12"
EPL_YEAR = 2019

parser = argparse.ArgumentParser(description="Compute the dualization gap")
parser.add_argument("--source", choices=list(EPL_FILES), default=EPL_SOURCE)
parser.add_argument("--year", type=int, default=EPL_YEAR)
args = parser.parse_args()

# ── 1. EPRC, EPT and gap ────────────────────────────────────────────────────
epl = read_epl_gap(args.source, args.year)
print(f"EPL source: {EPL_FILES[args.source].name}, Version 4, {args.year}")

# ── 2. Eurostat temporary employment share (supplementary) ───────────────────
euro = pd.read_csv(RAW_DIR / "estat_lfsi_pt_a_en.csv")
euro = euro[
    (euro["wstatus"] == "EMP_TEMP")
    & (euro["sex"] == "T")
    & (euro["age"] == "Y15-64")
].copy()
euro["OBS_VALUE"] = pd.to_numeric(euro["OBS_VALUE"], errors="coerce")
euro = euro.dropna(subset=["OBS_VALUE"])
# Most recent year per country
euro = euro.sort_values(["geo", "TIME_PERIOD"], ascending=[True, False])
euro = euro.groupby("geo").first().reset_index()
euro["country_iso3"] = euro["geo"].map(ISO2_TO_ISO3)
euro = euro.dropna(subset=["country_iso3"])
euro = euro[["country_iso3", "OBS_VALUE"]].rename(
    columns={"OBS_VALUE": "temp_share"}
)

# ── 3. Assemble final output ────────────────────────────────────────────────
out = epl.merge(euro, on="country_iso3", how="left")
out = out[["country_iso3", "country_name", "eprc", "ept",
           "dualization_gap", "year", "temp_share"]].copy()
out = out.sort_values("dualization_gap", ascending=False).reset_index(drop=True)

# ── 4. Validate ─────────────────────────────────────────────────────────────
print(f"EPL gap computed for {len(out)} countries.\n")
print(out[["country_iso3", "country_name", "eprc", "ept",
           "dualization_gap"]].to_string(index=False))

# Spot checks
nordic = out[out["country_iso3"].isin(["DNK", "SWE", "NOR", "FIN"])]
southern = out[out["country_iso3"].isin(["ESP", "ITA", "GRC", "PRT"])]
deu = out[out["country_iso3"] == "DEU"]
print(f"\nNordic mean gap:    {nordic['dualization_gap'].mean():.3f}")
print(f"Southern mean gap:  {southern['dualization_gap'].mean():.3f}")
print(f"Germany gap:        {deu['dualization_gap'].values[0]:.3f}")

# ── 5. Save ─────────────────────────────────────────────────────────────────
_epl_path = PROCESSED_DIR / "epl_gap.csv"
out.to_csv(_epl_path, index=False)
print(f"\nSaved to {_epl_path}")
