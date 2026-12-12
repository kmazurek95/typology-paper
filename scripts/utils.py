"""Shared utilities for the typology paper data pipeline."""

from pathlib import Path

import matplotlib.pyplot as plt

# ── Paths ────────────────────────────────────────────────────────────────────
ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
FIGURES_DIR = ROOT_DIR / "figures"
OUTPUT_DIR = ROOT_DIR / "output"


# Ensure output directories exist
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ── Country code mappings ────────────────────────────────────────────────────

ISO2_TO_ISO3 = {
    "AT": "AUT", "AU": "AUS", "BE": "BEL", "BG": "BGR", "CA": "CAN",
    "CH": "CHE", "CL": "CHL", "CY": "CYP", "CZ": "CZE", "DE": "DEU",
    "DK": "DNK", "EE": "EST", "EL": "GRC", "ES": "ESP", "FI": "FIN",
    "FR": "FRA", "GB": "GBR", "GR": "GRC", "HR": "HRV", "HU": "HUN",
    "IE": "IRL", "IL": "ISR", "IS": "ISL", "IT": "ITA", "JP": "JPN",
    "KR": "KOR", "LT": "LTU", "LU": "LUX", "LV": "LVA", "ME": "MNE",
    "MK": "MKD", "MT": "MLT", "MX": "MEX", "NL": "NLD", "NO": "NOR",
    "NZ": "NZL", "PL": "POL", "PT": "PRT", "RO": "ROU", "RS": "SRB",
    "SE": "SWE", "SG": "SGP", "SI": "SVN", "SK": "SVK", "TR": "TUR",
    "US": "USA",
}

NAME_TO_ISO3 = {
    "Australia": "AUS", "Austria": "AUT", "Belgium": "BEL", "Bulgaria": "BGR",
    "Canada": "CAN", "Chile": "CHL", "Colombia": "COL", "Costa Rica": "CRI",
    "Croatia": "HRV", "Cyprus": "CYP", "Czech Republic": "CZE", "Czechia": "CZE",
    "Denmark": "DNK", "Estonia": "EST", "Finland": "FIN", "France": "FRA",
    "Germany": "DEU", "Greece": "GRC", "Hungary": "HUN", "Iceland": "ISL",
    "Ireland": "IRL", "Israel": "ISR", "Italy": "ITA", "Japan": "JPN",
    "Korea": "KOR", "South Korea": "KOR", "Latvia": "LVA", "Lithuania": "LTU",
    "Luxembourg": "LUX", "Mexico": "MEX", "Montenegro": "MNE",
    "Netherlands": "NLD", "New Zealand": "NZL", "Norway": "NOR",
    "Poland": "POL", "Portugal": "PRT", "Romania": "ROU", "Serbia": "SRB",
    "Singapore": "SGP", "Slovak Republic": "SVK", "Slovakia": "SVK",
    "Slovenia": "SVN", "Spain": "ESP", "Sweden": "SWE", "Switzerland": "CHE",
    "Türkiye": "TUR", "Turkey": "TUR", "United Kingdom": "GBR",
    "United States": "USA",
}

CNTRYID_TO_ISO3 = {
    36: "AUS", 40: "AUT", 56: "BEL", 124: "CAN", 152: "CHL",
    191: "HRV", 203: "CZE", 208: "DNK", 233: "EST", 246: "FIN",
    250: "FRA", 276: "DEU", 348: "HUN", 372: "IRL", 376: "ISR",
    380: "ITA", 392: "JPN", 410: "KOR", 428: "LVA", 440: "LTU",
    528: "NLD", 554: "NZL", 578: "NOR", 616: "POL", 620: "PRT",
    702: "SGP", 703: "SVK", 724: "ESP", 752: "SWE", 756: "CHE",
    826: "GBR", 840: "USA",
}

ISO3_TO_NAME = {v: k for k, v in NAME_TO_ISO3.items()}

# ── OECD employment protection (EPL) data ────────────────────────────────────
# The OECD revised the Version 4 series in 2026, including past years.
EPL_FILES = {
    "2026-12": RAW_DIR / ("oecd_epl_DSD_EPL-DF_EPL_all-versions_all-years"
                          "_downloaded_2026-12-04.csv"),  # revised data
    "2026-04": RAW_DIR / "oecd_epl_v4.csv",               # before the revision
}


def read_epl_gap(source, year):
    """Version 4 EPRC, EPT and their gap for one year, one row per country.

    source is a key of EPL_FILES. Countries without both values are dropped.
    """
    import pandas as pd

    d = pd.read_csv(EPL_FILES[source])
    d = d[(d["VERSION"] == "VERSION4") & (d["TIME_PERIOD"] == year)
          & (d["REF_AREA"] != "OECD")].dropna(subset=["OBS_VALUE"])
    cols = ["REF_AREA", "Reference area", "OBS_VALUE"]
    eprc = d.loc[d["MEASURE"] == "EPL_OV", cols].rename(columns={"OBS_VALUE": "eprc"})
    ept = d.loc[d["MEASURE"] == "EPL_T", ["REF_AREA", "OBS_VALUE"]].rename(
        columns={"OBS_VALUE": "ept"})
    out = eprc.merge(ept, on="REF_AREA", validate="one_to_one").rename(
        columns={"REF_AREA": "country_iso3", "Reference area": "country_name"})
    assert len(out), f"no Version 4 data for {year} in {EPL_FILES[source].name}"
    out["dualization_gap"] = out["eprc"] - out["ept"]
    out["year"] = year
    return out.sort_values("country_iso3").reset_index(drop=True)


# ── PIAAC International Data Explorer export ─────────────────────────────────
# The Netherlands' PIAAC Cycle 2 public-use file has not been released; its
# Cycle 2 means come from an unedited Excel export of the PIAAC International
# Data Explorer (Cycle 2, ages 16-65, "All adults", statistic "Average"),
# accessed 2026-11-23 at https://piaacdataexplorer.oecd.org/ide/idepiaac/.
# See scripts/compare_piaac_ide.py, which checks the export against the
# public-use files for the other 30 countries.
IDE_EXPORT = RAW_DIR / "piaac_ide_cycle2_workuse_accessed_2026-11-23.xls"
IDE_ACCESSED = "2026-11-23"
_IDE_TITLES = {  # matched on each sheet's report title
    "ict skills at work": "ict_use_work",          # ICTWORKC2
    "numeracy skills at work": "numeracy_use_work",  # NUMWORKC2
    "reading skills at work": "reading_use_work",    # READWORK (PUF: READWORKC2_T1)
}
# IDE jurisdictions that the public-use files cover as the country
_IDE_EXTRA_NAMES = {"Flanders (Belgium)": "BEL", "England (UK)": "GBR"}


def read_ide_export(path=IDE_EXPORT):
    """Country averages from the IDE export, one column per work-use index.

    Returns a DataFrame indexed by ISO3 with columns ict_use_work,
    numeracy_use_work and reading_use_work (full precision as exported).
    Jurisdictions without a value, or not mapped to a country, are dropped.
    """
    import pandas as pd
    import xlrd

    book = xlrd.open_workbook(str(path))
    cols = {}
    for sh in book.sheets():
        rows = [sh.row_values(r) for r in range(sh.nrows)]
        title = " ".join(str(v) for r in rows for v in r
                         if isinstance(v, str) and v.startswith("Averages")).lower()
        col = next(c for k, c in _IDE_TITLES.items() if k in title)
        hdr = next(i for i, r in enumerate(rows) if "Jurisdiction" in r and "Average" in r)
        j, a = rows[hdr].index("Jurisdiction"), rows[hdr].index("Average")
        vals = {}
        for r in rows[hdr + 1:]:
            name = str(r[j]).strip()
            iso3 = _IDE_EXTRA_NAMES.get(name, NAME_TO_ISO3.get(name))
            if iso3 and isinstance(r[a], float):
                assert iso3 not in vals, f"two IDE rows map to {iso3}"
                vals[iso3] = r[a]
        cols[col] = vals
    assert set(cols) == set(_IDE_TITLES.values()), f"missing sheets: {cols.keys()}"
    df = pd.DataFrame(cols)[list(_IDE_TITLES.values())]
    df.index.name = "country_iso3"
    return df
ISO3_TO_NAME.update({
    "CZE": "Czechia", "KOR": "Korea", "SVK": "Slovakia",
    "TUR": "Türkiye", "GBR": "United Kingdom", "USA": "United States",
})

# ── Cluster labels and colours ───────────────────────────────────────────────

CLUSTER_LABELS = {
    1: "Complementary + Narrow gap",
    2: "Complementary + Deep gap",
    3: "Displacement + Narrow gap",
    4: "Displacement + Deep gap",
}

# Short labels written to typology_positions.csv (`cluster_label`). The paper
# names the cells Cell 1 to Cell 4; it does not use welfare-regime names, which
# an earlier version of this file carried (Nordic, Continental, Liberal,
# Southern) and which misdescribe the members (e.g. Spain and Estonia in
# Cell 1, Sweden in Cell 4).
CLUSTER_SHORT = {
    1: "Cell 1",
    2: "Cell 2",
    3: "Cell 3",
    4: "Cell 4",
}

CLUSTER_COLORS = {
    1: "#4477AA",   # blue   — Cell 1 (complementary, narrow gap)
    2: "#EE6677",   # red    — Cell 2 (complementary, deep gap)
    3: "#228833",   # green  — Cell 3 (displacement, narrow gap)
    4: "#CCBB44",   # yellow — Cell 4 (displacement, deep gap)
}


def setup_plot_style():
    """Configure matplotlib for clean academic figures."""
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.grid": False,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.family": "sans-serif",
        "font.size": 11,
        "axes.labelsize": 12,
        "axes.titlesize": 13,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.fontsize": 9,
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    })
