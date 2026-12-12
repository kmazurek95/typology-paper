"""
Script 03b: AIOE External Validation

Validates the PIAAC-derived task complexity index (Axis 1, PC1) against
country-level Felten AIOE scores aggregated using Eurostat employment shares
by ISCO-08 major group.

By default the employment counts are read from the committed
data/processed/eurostat_emp_by_isco.csv, which holds the values of Eurostat
table lfsa_eisn2 as downloaded on 16 April 2026 (the values behind the paper).
Eurostat has revised some of these values since, so a fresh download no longer
reproduces the published correlation exactly. With --download, the script
downloads the table again, reports which countries' values differ from the
committed file and the correlation they give, and leaves the committed files
unchanged.

Steps
-----
1. Read the committed employment counts, or (--download) download Eurostat
   table lfsa_eisn2 (employment by NACE, ISCO-08, sex, age) and:
   a. filter to: both sexes, age 15+, all industries (the NACE TOTAL row only),
      ISCO major groups OC1-OC9. Armed forces (OC0) are excluded from both the
      numerator and the employment denominator, so shares sum to one.
      The industry sections are NOT summed: the table carries TOTAL alongside
      the sections, and adding both counts employment twice, unevenly
      (sections are missing or suppressed in some country-occupation cells).
   b. take each country's most recent year. Countries whose latest year is
      earlier than REFERENCE_YEAR (2023) are excluded and listed. Eurostat
      codes the United Kingdom as "UK", which is mapped to GBR here so that
      this rule, not a missing code, is what excludes it (its series ends in
      2019). The committed file holds only the countries that pass this rule;
      the UK's rows from the same download are in a separate committed file.
2. Aggregate AIOE scores from script 03 output to 1-digit ISCO.
3. Compute employment-weighted mean AIOE per country.
4. Merge with typology positions (script 05 output) for PC1 and cell.
5. Report Pearson r and Spearman rho, plus the correlation
   with the excluded UK added back (sensitivity reported in footnote 1).

Inputs
------
- data/processed/eurostat_emp_by_isco.csv  (committed; Eurostat lfsa_eisn2,
  downloaded 16 April 2026, countries with 2023 data)
- data/processed/eurostat_emp_by_isco_gbr.csv  (committed; the UK's rows from
  the same download, used only for the UK sensitivity)
- with --download, Eurostat lfsa_eisn2 itself instead of these two files
- data/processed/aioe_isco08.csv  (4-digit AIOE from script 03)
- data/processed/typology_positions.csv  (from script 05)

Output
------
Default:
- data/processed/pca_aioe_validation.csv
With --download (the committed files are not changed):
- data/raw/eurostat_lfsa_eisn2.csv  (the raw download, ~18 MB; not in the repository)
- output/eurostat_emp_by_isco_download.csv
- output/pca_aioe_validation_download.csv
"""

import argparse
import io
import os
import sys
import urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np
import pandas as pd
from scipy import stats

from utils import RAW_DIR, PROCESSED_DIR, OUTPUT_DIR, ISO2_TO_ISO3, CLUSTER_SHORT

parser = argparse.ArgumentParser(description="Validate Axis 1 against AIOE")
parser.add_argument(
    "--download", action="store_true",
    help="download Eurostat lfsa_eisn2 again and compare it with the committed "
         "values (the committed files are not changed)")
args = parser.parse_args()

# ── 1. Employment counts by ISCO major group ───────────────────────────────

# Full table download: all NACE sectors, both sexes, both age groups,
# ISCO 1-digit codes, years 2019-2023. We filter after loading.
EUROSTAT_URL = (
    "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/"
    "lfsa_eisn2"
    "?format=SDMX-CSV"
    "&startPeriod=2019&endPeriod=2023"
)

RAW_PATH = RAW_DIR / "eurostat_lfsa_eisn2.csv"
COMMITTED_EMP = PROCESSED_DIR / "eurostat_emp_by_isco.csv"
# The UK's rows from the same 16 April 2026 download (latest year 2019), kept
# apart because the reference-year rule excludes them from the main file.
COMMITTED_EMP_GBR = PROCESSED_DIR / "eurostat_emp_by_isco_gbr.csv"

# Reference-year rule (footnote 1): the validation uses 2023 data. A country
# whose latest year is earlier is excluded, and reported.
REFERENCE_YEAR = 2023

# Eurostat uses "UK" for the United Kingdom, not "GB".
EUROSTAT_GEO_FIX = {"UK": "GB"}


def to_iso3(geo):
    return geo.replace(EUROSTAT_GEO_FIX).map(ISO2_TO_ISO3)


def download_eurostat():
    """Download Eurostat lfsa_eisn2 table; save the raw file to data/raw."""
    print("Downloading Eurostat lfsa_eisn2 (this may take a minute) ...")
    req = urllib.request.Request(
        EUROSTAT_URL,
        headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read()
    except Exception as e:
        print(f"  Download failed: {e}")
        sys.exit(1)
    RAW_PATH.write_bytes(raw)
    print(f"  Saved to {RAW_PATH} ({len(raw):,} bytes)")
    return pd.read_csv(io.BytesIO(raw))


def process_eurostat(euro):
    """Filter the raw table; return (emp, emp_all_years, stale)."""
    euro = euro.copy()
    euro.columns = [c.strip().lower() for c in euro.columns]

    # Keep only ISCO major groups OC1 .. OC9 (armed forces, OC0, excluded)
    euro = euro[euro["isco08"].str.match(r"^OC[1-9]$", na=False)].copy()
    euro["isco_1digit"] = euro["isco08"].str.replace("OC", "").astype(int)

    # Filter: both sexes, age 15+ (broadest working-age population), all
    # industries. Use the TOTAL row only; do not sum the NACE sections.
    euro = euro[(euro["sex"] == "T") & (euro["age"] == "Y_GE15")
                & (euro["nace_r2"] == "TOTAL")]

    euro["obs_value"] = pd.to_numeric(euro["obs_value"], errors="coerce")
    euro = euro.dropna(subset=["obs_value"])
    euro = euro[euro["obs_value"] > 0]

    # Most recent year per country
    euro["time_period"] = pd.to_numeric(euro["time_period"], errors="coerce")
    latest_year = euro.groupby("geo")["time_period"].max().reset_index()
    latest_year.columns = ["geo", "latest_year"]
    euro = euro.merge(latest_year, on="geo")
    euro = euro[euro["time_period"] == euro["latest_year"]]

    # One TOTAL row per country x major group (sum is a no-op guard)
    emp = (
        euro
        .groupby(["geo", "isco_1digit", "time_period"])["obs_value"]
        .sum()
        .reset_index()
    )
    emp["country_iso3"] = to_iso3(emp["geo"])
    emp = emp.dropna(subset=["country_iso3"])

    last_year = emp.groupby("country_iso3")["time_period"].max()
    stale = last_year[last_year < REFERENCE_YEAR]
    emp = emp.rename(columns={"time_period": "year"})
    emp["year"] = emp["year"].astype(int)
    emp_all_years = emp.copy()          # kept for the UK sensitivity check
    emp = emp[~emp["country_iso3"].isin(stale.index)]
    return emp, emp_all_years, stale


def load_committed(path=COMMITTED_EMP):
    emp = pd.read_csv(path)
    emp["country_iso3"] = to_iso3(emp["geo"])
    assert emp["country_iso3"].notna().all(), f"unmapped country code in {path.name}"
    return emp


# Compute employment shares within each country (OC1-OC9 sum to one)
def add_shares(frame):
    frame = frame.copy()
    frame["emp_share"] = (frame["obs_value"]
                          / frame.groupby("country_iso3")["obs_value"].transform("sum"))
    return frame


committed = load_committed()
gbr = load_committed(COMMITTED_EMP_GBR)
if args.download:
    emp, emp_all_years, stale = process_eurostat(download_eurostat())
    print(f"\nExcluded (latest Eurostat year before {REFERENCE_YEAR}): "
          + (", ".join(f"{c} ({int(y)})" for c, y in stale.items()) or "none"))
    emp_all_years = add_shares(emp_all_years)
else:
    print(f"Using the committed Eurostat values in {COMMITTED_EMP}")
    print("  (lfsa_eisn2 as downloaded on 16 April 2026; run with --download "
          "to compare with Eurostat's current values)")
    emp = committed
    stale = gbr.groupby("country_iso3")["year"].max()
    print(f"\nThe UK is excluded (latest Eurostat year {int(stale['GBR'])}, before "
          f"{REFERENCE_YEAR}); its values are in {COMMITTED_EMP_GBR.name}")
    emp_all_years = add_shares(pd.concat([committed, gbr], ignore_index=True))

emp = add_shares(emp)

# ── 2. Aggregate AIOE to 1-digit ISCO ─────────────────────────────────────

aioe4 = pd.read_csv(PROCESSED_DIR / "aioe_isco08.csv")
aioe4["isco_1digit"] = aioe4["isco08_code"].astype(str).str[:1].astype(int)

aioe1 = (
    aioe4
    .groupby("isco_1digit")
    .agg(aioe_score=("aioe_score", "mean"))
    .reset_index()
)
print(f"\nAIOE 1-digit scores:")
print(aioe1.to_string(index=False))

# ── 3. Employment-weighted mean AIOE per country ──────────────────────────

def weighted_aioe(frame):
    m = frame.merge(aioe1, on="isco_1digit", how="inner")
    assert len(m) == len(frame), "an ISCO major group has no AIOE score"
    m["weighted_aioe"] = m["emp_share"] * m["aioe_score"]
    return (m.groupby("country_iso3")
            .agg(mean_aioe=("weighted_aioe", "sum"))
            .reset_index())

# ── 4. Merge with typology positions ───────────────────────────────────────

typo = pd.read_csv(PROCESSED_DIR / "typology_positions.csv")
typo = typo[["country_iso3", "task_profile_pc1", "cluster", "cluster_label"]]


def validation_frame(emp_frame):
    val = typo.merge(weighted_aioe(emp_frame), on="country_iso3", how="inner")
    return val.sort_values("country_iso3").reset_index(drop=True)


val = validation_frame(emp)

print(f"\nValidation dataset: {len(val)} countries")
print(val.to_string(index=False))

# ── 5. Compute and report correlation ──────────────────────────────────────

r, p = stats.pearsonr(val["task_profile_pc1"], val["mean_aioe"])
rho, p_s = stats.spearmanr(val["task_profile_pc1"], val["mean_aioe"])

print(f"\n{'='*50}")
if args.download:
    print("Eurostat values downloaded today:")
print(f"Pearson  r   = {r:.4f}  (p = {p:.6f})")
print(f"Spearman rho = {rho:.4f}  (p = {p_s:.6f})")
print(f"N = {len(val)} European countries")
print(f"{'='*50}")

# Sensitivity (footnote 1): add back countries excluded by the reference-year
# rule, using their latest available year. Not saved; printed only. By default
# the UK's values come from the committed eurostat_emp_by_isco_gbr.csv.
if len(stale):
    val_all = validation_frame(emp_all_years)
    added = sorted(set(val_all["country_iso3"]) - set(val["country_iso3"]))
    r_all, p_all = stats.pearsonr(val_all["task_profile_pc1"], val_all["mean_aioe"])
    print(f"With {', '.join(added)} added back (latest year): "
          f"N = {len(val_all)}, r = {r_all:.4f} (p = {p_all:.6f})")

# ── 6. Save, or compare the download with the committed values ─────────────

if not args.download:
    val.to_csv(PROCESSED_DIR / "pca_aioe_validation.csv", index=False)
    print(f"\nSaved {PROCESSED_DIR / 'pca_aioe_validation.csv'}")
else:
    keys = ["geo", "isco_1digit"]
    # Compare every country at its latest year, the UK included
    committed_all = pd.concat([committed, gbr], ignore_index=True)
    cmp_ = committed_all[keys + ["year", "obs_value"]].merge(
        emp_all_years[keys + ["year", "obs_value"]], on=keys, how="outer",
        suffixes=("_committed", "_download"), indicator=True)
    differs = (
        (cmp_["_merge"] != "both")
        | (cmp_["year_committed"] != cmp_["year_download"])
        | ~np.isclose(cmp_["obs_value_committed"], cmp_["obs_value_download"],
                      rtol=0, atol=1e-9)
    )
    changed = cmp_[differs]
    in_validation = set(val["country_iso3"])
    print(f"\nComparison with the committed values ({COMMITTED_EMP.name} and "
          f"{COMMITTED_EMP_GBR.name}, "
          f"16 April 2026 download):")
    if changed.empty:
        print("  No country's values differ.")
    for geo, rows in changed.groupby("geo"):
        iso3 = to_iso3(pd.Series([geo])).iloc[0]
        note = ("one of the validation countries" if iso3 in in_validation
                else "not one of the validation countries")
        if (rows["_merge"] == "left_only").all():
            print(f"  {geo}: in the committed file only ({note})")
            continue
        if (rows["_merge"] == "right_only").all():
            print(f"  {geo}: in the download only ({note})")
            continue
        print(f"  {geo}: {len(rows)} of 9 occupation groups differ ({note})")
        for _, row in rows.iterrows():
            print(f"      ISCO {int(row['isco_1digit'])}: committed "
                  f"{row['obs_value_committed']:.1f}, download "
                  f"{row['obs_value_download']:.1f}")

    def pearson(emp_frame):
        v = validation_frame(add_shares(emp_frame))
        return stats.pearsonr(v["task_profile_pc1"], v["mean_aioe"])[0]
    print(f"\nPearson r with the committed values: {pearson(committed):.6f}; "
          f"with the UK added back: {pearson(committed_all):.6f}")
    print(f"Pearson r with the downloaded values: {r:.6f}; with the UK added "
          f"back: {pearson(emp_all_years):.6f}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    emp_out = (emp[["geo", "isco_1digit", "year", "obs_value"]]
               .sort_values(["geo", "isco_1digit"]))
    emp_out.to_csv(OUTPUT_DIR / "eurostat_emp_by_isco_download.csv", index=False)
    val.to_csv(OUTPUT_DIR / "pca_aioe_validation_download.csv", index=False)
    print(f"\nSaved {OUTPUT_DIR / 'eurostat_emp_by_isco_download.csv'} and "
          f"{OUTPUT_DIR / 'pca_aioe_validation_download.csv'}")
    print("The committed files in data/processed are unchanged.")
