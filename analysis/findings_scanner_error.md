# Scanner error ranges (as measured in this project)

December 2026. Collected from the tests in findings_bends.md, findings_out_of_round.md,
findings_error_budget.md and findings_template_falsify.md. All in um.

| what | Keyence (Petrie-0525) | Revopoint (Petrie-1225) | UnchartedX structured light | how measured |
|---|---|---|---|---|
| fine point noise (scatter along a profile line, upper bound: includes real fine roughness) | 15-26 | 12-18 (UC6347 62) | 7 (Vase), 18 (Vase-5 WM) | template test "noise" |
| calibration ball, shape error | (balls too short for this test) | 0.8 rms, 4 noise | - | sphere-revo |
| fine ripple round the jar, periods 6-45 deg | 10-60, does not repeat; about 30 deg period = view steps | similar size | about 10 | oor_fine |
| axis bow (bent centre line) | 20-70, random direction each session | not tested with repeats | below about 30 (dial gauges agree) | repeat scans |
| whole-jar radius, scan against scan after lining up | 35-97 rms (UC5408A 35, UC15606 46, UC15603 71, UC14996 74, UC15604 97) | - | - | radius-profile match |
| oval size, scan against scan | about 10-30 (UC5408A); up to about 80 on UC14996 bands | - | about 3 (Vase-5 vs WM, same raw scan) | repeat scans |
| handle dip, scan against scan | about 1-20 (UC5408A -618/-619; UC14996 -59/-61; UC15606 -31/-8) | - | - | repeat scans |
| 5-10 mm hills and hollows: part that does not repeat | roughly half or more (match 0.68-0.76 on two jars; 0-0.27 on three) | - | - | repeat scans with wrong-angle baseline |
| effect of the scan's own gaps (perfect copy with the real gaps) | 15 (UC15606) to 60-430 on gappy scans | 4-14 (UC6347) | - | gap-matched copies |
| hand-reworked scans (views turned by hand) | can disagree completely (UC15604) | - | - | repeat scans |

## In short
- Around the jar, on a well-covered Keyence scan, expect about 20-50 um of error; more where the scan has big gaps.
- Up the jar (axis straightness), about 20-70 um: too much to see a bent axis.
- Large, smooth features (oval, handle dip) repeat to about 10-30 um, so anything over about 100 um is solid.
- Fine features under about 50 um cannot be trusted from one scan.
- The UnchartedX scans' total leftover is only 10-20 um, so their scanner error is at most about that. This
  matches the roughly 20 um quoted for that scanner.
- These are measured differences between scans and against perfect copies, not the makers' specifications.
