# Data in data/raw

Data downloaded from other sources and read by the scripts. Only those permitted for redistribution are included here; others need to be downloaded manually or are automatically downloaded by the relevant script. Details of source, date downloaded and conditions of use are given in the top-level README under "Rights" and "Sources and dates of downloaded data".

## Files included

| File | Description | Read by |
|---|---|---|
| `oecd_epl_DSD_EPL-DF_EPL_all-versions_all-years_downloaded_2026-12-04.csv` | Strictness of employment protection, all versions and years, after 2026 revision by the OECD (accessed 4 December 2026) | `01_clean_epl.py`, `compare_epl_versions.py`, `text_statistics.py` |
| `oecd_epl_v4.csv` | Strictness of employment protection, v4 (accessed April 2026, prior to 2026 revision) | `01_clean_epl.py` (with option `--source 2026-04`), `compare_epl_versions.py`, `text_statistics.py` |
| `estat_lfsi_pt_a_en.csv` | Percentage working part-time and on temporary contracts | `01_clean_epl.py` |
| `isco_soc_crosswalk.xls` | Crosswalk between ISCO-08 and SOC 2010 | `03_crosswalk_aioe.py` |
| `2022_RTM.xlsx` | OECD (2023), Main Findings from the 2022 OECD Risks that Matter Survey, Collected Statlinks, https://doi.org/10.1787/70aea928-en. Published country-level aggregates | `07_descriptive.py`, `sensitivity_cutpoints.py`, `compare_epl_versions.py`, `text_statistics.py` |
| `piaac_ide_cycle2_workuse_accessed_2026-11-23.xls` | PIAAC International Data Explorer, Cycle 2 means of skill use at work for all countries (accessed 23 November 2026). Published aggregate | `02_clean_piaac.py`, `compare_piaac_ide.py` |

## Files to be manually downloaded

- All PIAAC Cycle 2 public-use files, i.e. 30 files beginning `prg` and ending `p2.csv`, approximately 1.5GB altogether. After completing the form and agreeing to the terms at https://survey.oecd.org/index.php?r=survey/index&sid=424913&lang=en, download from https://webfs.oecd.org/piaac/cy2-puf-data/CSV/. Files for Israel and Korea are zipped and need to be decompressed.
- PIAAC Cycle 1 public-use file for the Netherlands, i.e. `prgnldp1.csv` (19MB), from https://webfs.oecd.org/piaac/cy1-puf-data/CSV/.
- Microdata for the OECD Risks that Matter 2022 survey. Available on request from the OECD: http://oe.cd/rtm. Read only by `intro_retraining_rtm2022.py`, which expects it to be saved as `data/OECD_RTM_2022_Public_Use_Microdata/FinalData_dta/FinalData_dta/OECD_RTM_2022_Public_Use_Microdata.dta`.

As described above, all of these files fall under terms prohibiting redistribution, so none would be included in the git repository, assuming they are saved as indicated.

## Files automatically downloaded

- `AIOE_DataAppendix.xlsx`: AIOE scores calculated by Felten, Raj and Seamans (2021). Downloaded by `03_crosswalk_aioe.py` from https://github.com/AIOE-Data/AIOE at a specific commit. Not redistributed, as no license appears to apply.
- `eurostat_lfsa_eisn2.csv`: number employed by ISCO occupation and NACE industry, about 18MB. Only downloaded if the flag `--download` is included when running `03b_validate_aioe.py`, which otherwise uses the committed files `data/processed/eurostat_emp_by_isco.csv` and `data/processed/eurostat_emp_by_isco_gbr.csv`. It is downloaded directly from the Eurostat API.
