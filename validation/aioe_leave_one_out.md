# Validation of AIOE: sensitivity to exclusion of individual countries

**Date:** 17 April 2026; revised 23 November 2026 (twice)

**Revision of 23 November 2026:** `03b_validate_aioe.py` incorrectly included the NACE 'TOTAL' category in addition to all individual NACE categories, resulting in varying degrees of double-counting. It now includes 'TOTAL' only, and excludes members of the armed forces (OC0) from total employment. All results shown here are therefore based on the amended calculation. Results from the original version were: r = 0.7087; LOO r ranging from 0.6684 (Hungary dropped) to 0.7712 (Spain dropped); mean 0.7087; SD 0.0247; with Sweden dropped 0.7592; p with Hungary dropped 0.001276 and with Switzerland dropped 0.001259.

**Second revision of 23 November 2026:** as described in `02_clean_piaac.py`, values for the Netherlands are now taken from Cycle 2, via the IDE, rather than from Cycle 1. As a result, all countries' PC1 values are marginally affected. Results shown here are from this version. Following the previous revision, they were: r = 0.7042; LOO r ranging from 0.6629 (Switzerland dropped) to 0.7654 (Spain dropped); mean 0.7042; SD 0.0246; with Sweden dropped 0.7539; p with Switzerland dropped 0.001445 and with Hungary dropped 0.001436.

Correlation of PIAAC task profile PC1 with employment-weighted mean Felten AIOE score, omitting each of the 21 European countries in turn. For all 21 countries: r = 0.7120; rho = 0.7130.

| Dropped | r | delta_r | rho | Flag |
|---|---|---|---|---|
| HUN | 0.6720 | -0.0400 | 0.6797 | influential (pulls r up) |
| CHE | 0.6723 | -0.0397 | 0.6902 | influential (pulls r up) |
| ITA | 0.6892 | -0.0228 | 0.6947 | |
| NOR | 0.6928 | -0.0192 | 0.7053 | |
| SVK | 0.6933 | -0.0187 | 0.6962 | |
| CZE | 0.6939 | -0.0181 | 0.6962 | |
| BEL | 0.7001 | -0.0119 | 0.7053 | |
| IRL | 0.7081 | -0.0040 | 0.7053 | |
| POL | 0.7091 | -0.0029 | 0.7023 | |
| DEU | 0.7094 | -0.0027 | 0.7188 | |
| FRA | 0.7109 | -0.0011 | 0.6977 | |
| DNK | 0.7113 | -0.0008 | 0.7053 | |
| NLD | 0.7123 | +0.0003 | 0.7128 | |
| AUT | 0.7167 | +0.0046 | 0.7008 | |
| LVA | 0.7183 | +0.0063 | 0.7053 | |
| EST | 0.7185 | +0.0065 | 0.7053 | |
| PRT | 0.7198 | +0.0078 | 0.7053 | |
| LTU | 0.7294 | +0.0174 | 0.7308 | |
| FIN | 0.7395 | +0.0275 | 0.7218 | |
| SWE | 0.7629 | +0.0509 | 0.7805 | influential (pulls r down) |
| ESP | 0.7725 | +0.0605 | 0.7850 | influential (pulls r down) |

- Minimum to maximum r: 0.6720 to 0.7725 (difference 0.101)
- Mean: 0.7120
- SD: 0.0243
- All positive, and p < .005; all p < .001 except 2 (p approximately 0.0012: Hungary 0.001173, Switzerland 0.001165). The text had stated that all were p < .001. These two values were p = .0012, not below .001, and the text was corrected after running `03c_loo_aioe.py`.

As anticipated (see footnote in Section 3.1), Spain makes the largest difference. Its omission increases r to 0.77, indicating that it is an extreme case. This therefore does nothing to weaken the validation. It supports the explanation offered in the footnote: Spain owes its task-profile score to a high score on ICT use, and PIAAC records ICT use only for workers who use a computer or other digital device at work (OECD, 2024a).

As also discussed there, the next highest is Sweden (r of 0.76 when omitted), for broadly the opposite reason, that is, a low task-profile score but high AIOE given the occupational distribution of its employment.

Hungary and Switzerland give the lowest leave-one-out correlations (r of 0.67 when omitted; 0.6723 for Switzerland and 0.6720 for Hungary). Hungary has the second lowest task profile (after Lithuania) and the lowest AIOE score. So although it is broadly in line with the overall relationship, it has a large effect as being at the bottom of both measures.

It can be seen that omission of any single country does not cause the sign or significance of the correlation to change.
