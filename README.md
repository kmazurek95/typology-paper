# AI Exposure, Labor Market Dualization and Welfare Politics: A Typology of 29 OECD Countries

Code and data accompanying the working paper "AI Exposure, Labor Market Dualization and Welfare Politics: A Typology of 29 OECD Countries" (Kaleb Mazurek, 2026).

29 OECD countries are located along two dimensions. One dimension is how intensively workers use ICT, numeracy and reading at work, measured by the first principal component of the three PIAAC Cycle 2 skill-use indices. The paper interprets it as a proxy for whether AI is more likely to displace or complement workers (see Sections 3.1 and 6.2). The other dimension is the degree of labor market dualization, proxied by the difference between the strictness of employment protection for regular and temporary contracts (OECD EPL v4). Each dimension is split at the median, dividing the countries into 4 groups. Welfare preferences, as measured in the OECD Risks that Matter 2022 survey (published country-level aggregates), are compared across the 4 groups.

The code and data under tag `v1` correspond to the version of the paper currently available online.

From April 2026 to December 2026, I used Claude (Opus and Fable models, via the Claude app and Claude Code) and Gemini models via Antigravity (including a Flash model, used only to query publicly available web information) to write and troubleshoot Python code used to read and manipulate data, run principal component analyses (PCAs), apply occupation crosswalks, calculate summary statistics, conduct robustness checks, generate figures, and replicate the paper's results, including queries to publicly available APIs. I ran all code used in the paper. Using this code and the data described in Appendix A and the Data Availability statement, I generated every statistic reported in the paper and checked the analysis code.

## How to cite

Mazurek, Kaleb (2026): AI Exposure, Labor Market Dualization and Welfare Politics: A Typology of 29 OECD Countries. Working paper.

## Layout

```text
scripts/ all scripts, to be run from top level
data/raw/ some third-party data (those permitted for redistribution; see data/raw/README.md)
data/processed/, all at country level and created by one of the scripts. In addition, there are 2 input files from Eurostat committed to the repository (data/processed/eurostat_emp_by_isco.csv and ..._gbr.csv), none of which is created by any script.
figures/ Figure 1, Figure 2 and Figure A1
validation/ table used as a benchmark by scripts/03c_loo_aioe.py; scripts/compare_epl_versions.py also writes validation/epl_version_comparison.txt here (gitignored)
```

## Installation

All code was written and run under Python 3.12. For output identical to the committed files, create a virtual environment with Python 3.12 and install the exact package versions in `requirements-lock.txt`. In Windows PowerShell (5.1 or later), run these lines one at a time from the top level:

```
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-lock.txt
.venv\Scripts\Activate.ps1
```

`requirements.txt` gives minimum versions only, as a looser alternative: `.venv\Scripts\python -m pip install -r requirements.txt`. With newer package versions, outputs may not match the committed files exactly.

If PowerShell does not allow `Activate.ps1` to run, use `.venv\Scripts\python` in place of `python` in the commands below. On macOS or Linux, use `python3.12 -m venv .venv` and `.venv/bin/python` instead.

## Replication

### Using only files in this repository

Country means of the three PIAAC skill-use indices, plus PC1, are in data/processed/task_profile.csv. Hence all values reported in the paper can be reproduced from data in this repository alone, with the exceptions of: the 31-country PCA in `02_clean_piaac.py` (requiring the PIAAC public-use files); the correlation with AIOE as computed by `03b_validate_aioe.py`, including the footnote 1 figure with the UK added (requiring the AIOE scores, which `03_crosswalk_aioe.py` downloads); and the 56%-86% range reported in the Introduction (requiring the RTM). `03c_loo_aioe.py` and `plot_aioe_validation.py` need no internet connection: they run from the committed `data/processed/pca_aioe_validation.csv`.

All of these scripts should be run from the top directory.

```
python scripts/01_clean_epl.py
python scripts/05_merge_typology.py
python scripts/appendix_table.py
python scripts/07_descriptive.py
python scripts/sensitivity_cutpoints.py
python scripts/plot_aioe_validation.py
python scripts/03c_loo_aioe.py
```

Specifically:

| Result | Script | File containing result |
|---|---|---|
| Countries' positions on each axis and allocation to cells | `01_clean_epl.py` and `05_merge_typology.py` | `data/processed/epl_gap.csv`, `data/processed/typology_positions.csv` |
| Correlation between the two axes, Section 5.1 (r = 0.19, p = .33, N = 29) | `compare_epl_versions.py` (version B) | printed to screen and `validation/epl_version_comparison.txt` |
| Appendix Table A1 | `appendix_table.py` | `data/processed/appendix_country_scores.csv` |
| Figure 1 | `07_descriptive.py` | `figures/figure1_medians.png` and `.pdf` |
| Figure 2 | `07_descriptive.py` | `figures/figure2_se.png` and `.pdf` |
| Means for each cell, Section 5.2 | `07_descriptive.py` (means and standard errors), `sensitivity_cutpoints.py` (means if ties broken up or down) | printed to screen |
| Figure A1 | `plot_aioe_validation.py` | `figures/figure_a1_pca_aioe_validation.png` |
| Jackknife, footnote 1 | `03c_loo_aioe.py` | `data/processed/aioe_loo_jackknife.csv`, `data/processed/aioe_loo_verification.txt` |

Each of the following runs using only data committed to the repository, and outputs to screen only, except as otherwise indicated:

- `pca_29_countries.py`: PCA using only the 29 countries in the typology (Appendix A.2)
- `compare_piaac_ide.py` and `check_nld_cycle1.py`: check values for the Netherlands (Appendix A.1)
- `compare_epl_versions.py` runs the typology using three variants of EPL: the revised version with 2019 values (used in the paper), the version downloaded in April 2026, again with 2019 values, and the revised version with 2023 values. It also outputs the results to `validation/epl_version_comparison.txt`.
- `text_statistics.py` outputs the values referred to in various points in the text, but not otherwise output by any script, namely: Abstract; 3.2; 5.1; 5.2; 6.1; Appendix A.1; footnote 1. In each case, the corresponding value in the paper is printed alongside.

### Including downloaded data

To reproduce all results, including the PCA and validation against AIOE:

1. Manually download PIAAC data (see below) and save in `data/raw`.
2. Run, from the top level, in the following order:

```
python scripts/01_clean_epl.py
python scripts/02_clean_piaac.py
python scripts/03_crosswalk_aioe.py
python scripts/05_merge_typology.py
python scripts/03b_validate_aioe.py
python scripts/03c_loo_aioe.py
python scripts/plot_aioe_validation.py
python scripts/07_descriptive.py
python scripts/sensitivity_cutpoints.py
python scripts/pca_29_countries.py
python scripts/compare_piaac_ide.py
python scripts/check_nld_cycle1.py
python scripts/appendix_table.py
python scripts/compare_epl_versions.py
python scripts/text_statistics.py
```

Note that `05_merge_typology.py` needs to be run before `03b_validate_aioe.py` (which requires `data/processed/typology_positions.csv`). The other files in `data/processed` can be deleted before running the scripts, to check that the scripts recreate them, except: `eurostat_emp_by_isco.csv` and `eurostat_emp_by_isco_gbr.csv`, which no script writes; `task_profile.csv` and `task_profile_nld_cycle1.csv`, unless the PIAAC files are present (only `02_clean_piaac.py` writes them); and `pca_aioe_validation.csv`, unless `03_crosswalk_aioe.py` can download the AIOE scores (only `03b_validate_aioe.py` writes it).

In addition, as described above, running `03_crosswalk_aioe.py` will cause the AIOE data to be downloaded (and so requires an internet connection). Running `03b_validate_aioe.py` will cause data to be downloaded only if the flag `--download` is included.

### Data to be manually downloaded

- PIAAC Cycle 2 public-use files. All 30 files beginning `prg` and ending `p2.csv`, approximately 1.5GB altogether. After completing the form and agreeing to the terms at https://survey.oecd.org/index.php?r=survey/index&sid=424913&lang=en, download from https://webfs.oecd.org/piaac/cy2-puf-data/CSV/ to `data/raw`. Files for Israel and Korea are zipped and need to be decompressed.
- PIAAC Cycle 1 public-use file for the Netherlands. `prgnldp1.csv` (19MB) from https://webfs.oecd.org/piaac/cy1-puf-data/CSV/, also saved in `data/raw`. If any of the 31 files is missing, `02_clean_piaac.py` will report which.
- Microdata for the OECD Risks that Matter 2022 survey. Required only by `intro_retraining_rtm2022.py`, to calculate the 56%-86% range cited in the Introduction. Can be requested from the OECD: http://oe.cd/rtm. Save the .dta file as `data/OECD_RTM_2022_Public_Use_Microdata/FinalData_dta/FinalData_dta/OECD_RTM_2022_Public_Use_Microdata.dta`, and run:

```
python scripts/intro_retraining_rtm2022.py
```

which prints the relevant results to screen.

All of these files fall under terms prohibiting redistribution, so none would be included in the git repository, assuming they are saved as indicated.

### Data automatically downloaded

- AIOE scores calculated by Felten, Raj and Seamans: `AIOE_DataAppendix.xlsx`. `03_crosswalk_aioe.py` will download this from https://github.com/AIOE-Data/AIOE, as of commit 3a893105b5e3f975a414d1416c5910b39b673de3. As there does not appear to be a license attached to any of the files at this website, none of this file or the resulting `aioe_isco08.csv` and `aioe_isco08_2digit.csv` are redistributed.
- Number employed by ISCO occupation: from Eurostat table lfsa_eisn2. As standard, `03b_validate_aioe.py` uses the files committed under data/processed/ (eurostat_emp_by_isco.csv and eurostat_emp_by_isco_gbr.csv). These were downloaded 16 April 2026 and are the values used in the paper. The former contains all countries reporting in 2023; the latter contains the UK, whose latest available year is 2019, included only for the calculation with the UK added (footnote 1). Some values have since been revised by Eurostat. If the flag `--download` is included, the script will re-download values for 2019-23 (to `data/raw/eurostat_lfsa_eisn2.csv`, about 18MB), identify any countries with revised values, and calculate the correlations using those values. These will be output to files in output/, with no change to the committed files. As of 10 December 2026, revised values were returned for France, Malta and Cyprus, and 2023 values for Montenegro. Only France is included in the set of 21 countries. There were no revisions for the UK. The resulting correlations were: r = 0.7121 (compared with 0.7120 using committed values); rho = 0.7130 (no change); and, with UK added, r = 0.7350 (0.7349 using committed values).

## Description of scripts

| Script | Description |
|---|---|
| `01_clean_epl.py` | Calculate difference between EPRC and EPT using OECD EPL v4, 2019. Option `--source 2026-04` uses the data downloaded in April 2026, prior to revision by the OECD |
| `02_clean_piaac.py` | Calculate country means for each of 3 indices of skill use at work, and the first principal component, from PIAAC Cycle 2 public-use files |
| `03_crosswalk_aioe.py` | Allocate AIOE scores (calculated by Felten et al. for US occupations) to ISCO-08 occupations |
| `03b_validate_aioe.py` | Correlate first principal component with mean AIOE score of employed persons, weighted by number employed (Figure A1 and footnote 1) |
| `03c_loo_aioe.py` | Jackknife of the above, leaving out one country at a time. Compare with `validation/aioe_leave_one_out.md` |
| `05_merge_typology.py` | Combine measures along the two dimensions, standardize and allocate countries to cells |
| `07_descriptive.py` | Create Figure 1; calculate means and standard errors of preferences in each cell and create Figure 2 |
| `plot_aioe_validation.py` | Create Figure A1 |
| `appendix_table.py` | Create Appendix Table A1, showing each country's value on each dimension and its allocated cell |
| `sensitivity_cutpoints.py` | Check effect of increasing or decreasing either cutpoint by 0.1 SD, to confirm that no more than 1 country changes cell, and calculate means by cell if observations equal to each median are assigned up or down (Section 5.2). |
| `pca_29_countries.py` | Verify that calculating the PCA using only the 29 countries gives the same values (to rounding) and cell allocations |
| `compare_piaac_ide.py` | Check that values from the PIAAC International Data Explorer (used only for the Netherlands) match means from the public-use file for the remaining 30 countries. |
| `check_nld_cycle1.py` | Check that no countries change cell if the Netherlands' Cycle 1 values are used. |
| `compare_epl_versions.py` | Run typology using three variants of EPL: the revised version with 2019 values (used in the paper), the version downloaded in April 2026, again with 2019 values, and the revised version with 2023 values. Outputs results to `validation/epl_version_comparison.txt`. |
| `text_statistics.py` | Outputs the values referred to in various points in the text, but not otherwise output by any script, namely: Abstract; 3.2; 5.1; 5.2; 6.1; Appendix A.1; footnote 1. In each case, the corresponding value in the paper is printed alongside. Runs using only data committed to the repository. |
| `intro_retraining_rtm2022.py` | Calculate percentages cited in the Introduction. Requires downloaded microdata |
| `utils.py` | Various definitions: directories, list of countries and their codes, functions to read data and set figure style |

## Rights

I certify that the author(s) of the manuscript have legitimate access to and permission to use the data used in this manuscript.

Details of third-party data used to generate files in this repository, and terms of redistribution:

- OECD: `oecd_epl_DSD_EPL-DF_EPL_all-versions_all-years_downloaded_2026-12-04.csv`, `oecd_epl_v4.csv` and `2022_RTM.xlsx` (and hence the values appearing in `epl_gap.csv`, `typology_positions.csv` and `appendix_country_scores.csv`). "Except where additional restrictions apply as stated above, you can extract from, download, copy, adapt, print, distribute, share and embed Data for any purpose, even for commercial use. You must give appropriate credit to the OECD by using the citation associated with the relevant Data, or, if no specific citation is available, you must cite the source information using the following format: OECD (year), (dataset name),(data source) DOI or URL (accessed on (date)). When sharing or licensing work created using the Data, you agree to include the same acknowledgment requirement in any sub-licenses that you grant, along with the requirement that any further sub-licensees do the same." https://www.oecd.org/en/about/terms-conditions.html, section 3, "Permitted Use", accessed 10 December 2026. All observations in `oecd_epl_DSD_EPL-DF_EPL_all-versions_all-years_downloaded_2026-12-04.csv` and `oecd_epl_v4.csv` are marked "Free (free for publication)".
- PIAAC International Data Explorer: `piaac_ide_cycle2_workuse_accessed_2026-11-23.xls`, downloaded from https://piaacdataexplorer.oecd.org/ide/idepiaac/ (and hence the values for the Netherlands appearing in `task_profile.csv` and `typology_positions.csv`). As this is provided by the OECD, the same terms as above apply.
- PIAAC public-use files (not included, but country-level means calculated from them appear in `task_profile.csv`, `task_profile_nld_cycle1.csv`, `typology_positions.csv`, `appendix_country_scores.csv` and `pca_aioe_validation.csv`). "Aggregated data may be included, provided that individual participants or schools’ responses cannot be identified." https://survey.oecd.org/index.php?r=survey/index&sid=424913&lang=en, accessed 10 December 2026.
- Eurostat: `estat_lfsi_pt_a_en.csv` (source of temp_share, which appears in epl_gap.csv and typology_positions.csv); table lfsa_eisn2 (source of values in eurostat_emp_by_isco.csv and eurostat_emp_by_isco_gbr.csv, used by `03b_validate_aioe.py`; the complete table is not committed). "Reuse of statistical data, metadata, publications, and other dissemination tools published on this website for commercial or non-commercial purposes is authorised provided the source is acknowledged." Data for countries outside the EU, EFTA and the official EU acceding and candidate countries may be reused only for non-commercial purposes. https://ec.europa.eu/eurostat/help/copyright-notice, accessed 10 December 2026.
- US Bureau of Labor Statistics: `isco_soc_crosswalk.xls`. "You are free to use our public domain material without specific permission". https://www.bls.gov/opub/copyright-information.htm, accessed 10 December 2026.
- Felten, Raj and Seamans: values appearing in `pca_aioe_validation.csv` calculated by me from their published AIOE scores. AIOE scores themselves are not included.
- Risks that Matter 2022 microdata: not included, and no data file in this repository is calculated from it (only results printed to screen by `intro_retraining_rtm2022.py`). Not permitted to redistribute file or publish individual observations. Conditions supplied with data: http://oe.cd/rtm

The relevant terms for re-use of the paper, its figures and other derived values are given in LICENSE-DATA-AND-PAPER, which also gives details of sources to be attributed.

## Sources and dates of downloaded data

All files downloaded are saved under data/raw, except the RTM microdata (saved under data/OECD_RTM_2022_Public_Use_Microdata/) and the lfsa_eisn2 values (committed under data/processed/). The date shown is the date downloaded, or the date accessed where marked as accessed.

- PIAAC public-use files, Cycle 2 (all countries) and Cycle 1 (Netherlands only). For Cycle 2: OECD (2024), Survey of Adult Skills 2023 (PIAAC Cycle 2), public-use files, https://webfs.oecd.org/piaac/cy2-puf-data/CSV/, downloaded 2-3 April 2026. For Cycle 1: OECD, Survey of Adult Skills (PIAAC Cycle 1), public-use files, https://webfs.oecd.org/piaac/cy1-puf-data/CSV/, downloaded 3 April 2026. Not included; see above. The following acknowledgment is required: "Programme for the International Assessment of Adult Competencies (PIAAC), Organisation for Economic Co-operation and Development (OECD), Paris".
- PIAAC International Data Explorer, Cycle 2. OECD (2024), Survey of Adult Skills 2023 (PIAAC Cycle 2), PIAAC International Data Explorer, https://piaacdataexplorer.oecd.org/ide/idepiaac/, accessed 23 November 2026. Selected Cycle 2, ages 16-65, "All adults", "Average" for variables ICTWORKC2, NUMWORKC2 and READWORK. File saved as downloaded, without any changes: `piaac_ide_cycle2_workuse_accessed_2026-11-23.xls`. Used to obtain values for the Netherlands, for which the public-use file has not yet been published.
- Strictness of employment protection. Data has been revised by the OECD in 2026, including for previous years. The revised data (v4, 2019) is used in the paper: `oecd_epl_DSD_EPL-DF_EPL_all-versions_all-years_downloaded_2026-12-04.csv`, OECD (2026), Strictness of employment protection, OECD Data Explorer, https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_EPL%40DF_EPL&df[ag]=OECD.ELS.JAI, downloaded 4 December 2026. Also included is the version downloaded in April 2026, prior to the revision: `oecd_epl_v4.csv`, OECD (2022), Strictness of employment protection, OECD Data Explorer, https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_EPL%40DF_EPL&df[ag]=OECD.ELS.JAI, downloaded 2 April 2026.
- OECD (2023), Main Findings from the 2022 OECD Risks that Matter Survey, Collected Statlinks, https://doi.org/10.1787/70aea928-en, accessed 2 April 2026: `2022_RTM.xlsx`. Published country-level aggregates; microdata not included. Relevant information is in sheets g3-5 and g3-7 (measures plotted in Figure 2 and reported in Section 5.2).
- Microdata from the Risks that Matter 2022 survey. "OECD (2022), Risks that Matter Survey: 2022 Public Use Microdata File. Available via http://oe.cd/rtm". Not included; available on request from the OECD. I am grateful to the OECD DELSA Directorate for providing me with the data.
- Number employed by ISCO occupation and NACE industry: Eurostat table lfsa_eisn2, available at https://doi.org/10.2908/lfsa_eisn2. Only the relevant values are committed (under data/processed/, as described above), downloaded 16 April 2026. Current values can be downloaded by running `03b_validate_aioe.py --download`.
- Percentage working part-time and on temporary contracts: Eurostat table lfsi_pt_a, https://ec.europa.eu/eurostat/databrowser/view/lfsi_pt_a/, accessed 2 April 2026: `estat_lfsi_pt_a_en.csv`. Read by `01_clean_epl.py` to create variable `temp_share`, although not subsequently used in any calculation.
- AIOE scores: Felten, Raj and Seamans (2021), https://doi.org/10.1002/smj.3286. Not included; downloaded by `03_crosswalk_aioe.py` from https://github.com/AIOE-Data/AIOE, as of commit 3a89310.
- Crosswalk between ISCO-08 and SOC 2010, 2012 version, updated 2015: US Bureau of Labor Statistics, https://www.bls.gov/soc/soccrosswalks.htm, accessed 2 April 2026: `isco_soc_crosswalk.xls`, tab "2010 SOC to ISCO-08". Read by `03_crosswalk_aioe.py`.

## Licensing

Scripts, `requirements.txt` and `requirements-lock.txt`: see `LICENSE-CODE` (MIT).

Paper, figures and other data files created by me: see `LICENSE-DATA-AND-PAPER` (CC-BY 4.0). Any values derived from third-party data, and any files containing them, remain subject to their original conditions of use.
