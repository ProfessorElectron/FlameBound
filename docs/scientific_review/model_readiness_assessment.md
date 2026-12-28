# Model Readiness Assessment

**Evidence snapshot:** Updated after the BASS-II Appendix A crosswalk, extraction, provisional coding, and source-coverage audit. No predictive or inferential model was fit.

## Evidence state

The harmonised table contains **zero verified records** and therefore zero verified independent experiments. The five primary CSVs contain 263 candidate rows under the corrected row-role rules. The BASS matrix has 121 complete composite-key candidates, all matching the PSI CSV; eight partial-key setup/operational notes and one annotation row do not add test candidates. These counts are not the number of independent experiments. The local BASS-II PSI snapshot and current NASA PSI-25 Version 4 table contain the same 129 data-row identifiers. The site's displayed pagination total of 130 includes the header row. The report Appendix A has 126 identifiers; Olson O20–O22 are absent there. A 126-row phrase-rule outcome sidecar exists, but every annotation is provisional and unverified. A separate local Ollama coding attempt did not produce a complete, schema-valid second-coder output, so no independent AI agreement result is claimed. There are still no verified outcome labels or class counts, so class balance cannot be calculated. The 19 blank cells in the BASS-II PSI CSV and the broader source-table blank counts are syntactic counts, not missingness over verified harmonised features. Whole payload classes (including SAFFIRE sensor/image data) are missing, and source tables use non-equivalent variables and grains. See the [data audit](../data_audit_report.md), [BASS-II coverage report](bass_ii_data_coverage.md), and [independent audit review](independent_audit_review.md) for source-specific evidence.

## Analysis status

| Analysis | Status | Basis and safe boundary |
|---|---|---|
| Descriptive statistics | **READY WITH RESTRICTIONS** | The field-availability audit can describe raw source-table presence by PI; other source-level summaries must remain stratified and labeled as unverified. No pooled physical summary or outcome rate is valid until row grain, units, repeated views, and definitions are verified. |
| Experimental coverage | **READY WITH RESTRICTIONS** | Repository/file availability and candidate-field presence are mapped in `bass_ii_data_coverage.md`. Coverage of the physical experiment domain is **NOT READY** because there are zero verified points and no validated common feature space. |
| Evidence similarity / Gower distance | **NOT READY** | Requires verified point-level variables, predeclared comparability strata, feature weights/ranges, missingness handling, and minimum compared-weight reporting. A distance is representation similarity, not prediction confidence. |
| Dimensionless parameter analysis | **NOT READY for experimental records; READY WITH RESTRICTIONS for formula/module design** | No verified row-level inputs or consistent gas/material properties. Definitions and input validation can be implemented with synthetic hand-checks, but no PSI point can be assigned a defensible Re/Gr/Da/etc. now. |
| Spread/extinction boundary estimation | **NOT SUPPORTED BY AVAILABLE DATA** | No verified outcome labels, independent point count, label counts, or common condition definitions. Do not estimate a boundary from candidate rows or qualitative study summaries. |
| Logistic regression or other predictive classification | **NOT READY** | Zero verified observations/outcomes, no estimable class balance, investigation confounding, no predictor overlap assessment, and no scientifically possible grouped validation. Python fit capability is irrelevant to evidence sufficiency. |
| Cross-investigation inference | **NOT READY** | Different apparatuses, sample geometry, flow conventions, oxygen representation, gravity labels, and outcome definitions. No five-investigation pooled inference is justified. |
| Lunar/partial-gravity prediction | **NOT SUPPORTED BY AVAILABLE DATA** | No relevant partial-gravity measurements. Microgravity and 1 g are distinct regimes, not endpoints for interpolation. No safety/certification claim is supported. |

## Statistical validity barriers

1. Independent experiment count is unknown; candidate rows may represent sample, condition, repeat, or summary records.
2. BASS has repeated year/matrix views and unresolved test/run/sample grain, but no unmatched complete primary-matrix keys. BASS-II has 126 report Appendix A identifiers and 129 matching records in both the local CSV and current NASA PSI table. The report-to-PSI count discrepancy and its reason remain unresolved.
3. SAFFIRE outcomes and sensor readings are missing locally; current fields are mostly nominal setup, summary, or image references.
4. No verified outcome classes means event counts, imbalance, sensitivity, calibration, and discrimination are undefined.
5. Investigation and PI are likely confounders with fuel, apparatus, protocol, and measurement definitions. Random row splits would leak source-specific structure and cannot validate transportability.
6. Oxygen mole fraction and pO2 are algebraically dependent when total pressure is also included. Do not count them as independent predictors without a predeclared estimand and identifiability analysis.
7. Missingness is structured by investigation/file type, not a random uniform omission; complete-case analysis could select a different apparatus/substudy.

## Gate before any model

The current BASS-II review artifacts are triage inputs only. Before accepting any annotation, verify the source row and exact observation text, establish whether the row represents an independent test/condition, resolve or document the O20–O22 discrepancy, and double-code a sample of outcomes using the rubric. For any proposed model, require verified same-row predictors and outcome, field units/bases, investigation/PI and apparatus identifiers, repeat structure, and source locators. Then report per-investigation verified counts, duplicates/repeats, field missingness, outcome counts, predictor overlap, and whether a grouped validation design is estimable. If entire investigations are held out, the number of groups may still be too small for reliable generalization estimates; document that limitation rather than substitute random row-level cross-validation. No model can be fit from the current header-only harmonised table.
