"""
Introduction figure: support for government retraining among workers who see
their job as at risk of automation (RTM 2022 microdata)

Among employed respondents in the 29 typology countries who say it is likely
or very likely that their job will be replaced by a robot, computer software,
an algorithm or AI (q41a = 3 or 4), the weighted share who support or strongly
support government re-training (q42b = 4 or 5). "Can't choose" answers are
excluded. Weighted with the survey weight `weight`. 23 countries have data.

Items (RTM 2022):
- s9   Employment status (Q4 2021); 1 = "Yes, I was in paid work"
- q41a How likely: job replaced by robot, computer, etc. (3 = Likely, 4 = Very likely)
- q42b Government action: Re-training (4 = Support, 5 = Strongly support)

DATA REQUIREMENT. This script needs the OECD Risks that Matter 2022 public-use
microdata (.dta), which are not in this repository: the OECD's terms do not
allow them to be redistributed. Request them from the OECD Directorate for
Employment, Labour and Social Affairs (see data/raw/README.md), then place the
file at the path in DTA below. Without it the script stops with a message.

Output
------
Printed only. Do not commit any file derived from the microdata.
"""

import os
import sys
import warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np
import pandas as pd

from utils import ROOT_DIR, PROCESSED_DIR

warnings.filterwarnings("ignore")

DTA = (ROOT_DIR / "data" / "OECD_RTM_2022_Public_Use_Microdata" / "FinalData_dta"
       / "FinalData_dta" / "OECD_RTM_2022_Public_Use_Microdata.dta")
if not DTA.exists():
    sys.exit(f"RTM 2022 microdata not found at {DTA}.\n"
             "They must be requested from the OECD; see data/raw/README.md.")

typo = pd.read_csv(PROCESSED_DIR / "typology_positions.csv")[
    ["country_iso3", "country_name", "z_task_profile", "z_dualization", "cluster_label"]]
TYPO_COUNTRIES = set(typo["country_iso3"])

df = pd.read_stata(DTA, convert_categoricals=False,
                   columns=["ctrcode", "s9", "q41a", "q42b", "weight"])

# Employed respondents in typology countries, valid answers only
sub = df[df["ctrcode"].isin(TYPO_COUNTRIES) & (df["s9"] == 1)].copy()
valid = sub[sub["q41a"].isin([1, 2, 3, 4]) & sub["q42b"].isin([1, 2, 3, 4, 5])].copy()

# At risk: q41a in (3, 4)
high_risk = valid[valid["q41a"].isin([3, 4])].copy()
high_risk["retrain_support"] = high_risk["q42b"].isin([4, 5])

result = (
    high_risk.groupby("ctrcode")
    .apply(lambda g: np.average(g["retrain_support"], weights=g["weight"]))
    .rename("pct_retrain").reset_index()
    .rename(columns={"ctrcode": "country_iso3"})
    .merge(typo, on="country_iso3", how="left")
    .sort_values("pct_retrain", ascending=False)
)

print("% of at-risk employed workers supporting government retraining:\n")
for _, row in result.iterrows():
    print(f"  {row['country_iso3']:4s} {row['country_name']:25s}  {row['pct_retrain']:.1%}  "
          f"(z_task={row['z_task_profile']:+.2f}, {row['cluster_label']})")

lo, hi = result.iloc[-1], result.iloc[0]
print(f"\nRange: {lo['pct_retrain']:.1%} ({lo['country_name']}) to "
      f"{hi['pct_retrain']:.1%} ({hi['country_name']}), {len(result)} countries")

print("\nAt-risk respondents with a valid q42b answer (unweighted n):")
print(high_risk.groupby("ctrcode").size().to_string())

print(f"\nShare perceiving high automation risk (q41a >= 3) among employed: "
      f"{(valid['q41a'].isin([3, 4])).mean():.1%}")
