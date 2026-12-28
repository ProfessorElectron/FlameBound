# Scientific Review Decision Log

**Date:** 2026-11-15

## Decisions made

1. **Keep zero verified harmonised rows.** The current table `data/processed/harmonised/test_points.csv` is correctly header-only; candidate source rows do not pass independent run, variable, outcome, and locator review.
2. **Keep source counts separate.** BASS has 121 CSV candidates, all matching complete primary-matrix keys; eight partial-key operational notes and one annotation row are not test candidates. BASS-II has 129 PSI labels versus 126 NASA/TM Appendix A identifiers. Neither count is promoted to independent test count.
3. **Do not convert unresolved BASS O2 or pressure.** `O2 % by volume` contains 0.221-scale values and the reviewed sources do not define that field's numeric scale. The SRD describes shuttle ambient pressure but gives no row-level measurement or explicit absolute/gauge convention; the matrix's `pressure, atm` values therefore remain unconverted.
4. **Distinguish BASS flow concepts without over-interpreting matrix values.** The SRD and collected paper identify fan setting and hot-wire-anemometer flow speed as separate quantities. This does not settle the mapping or segmentation of every as-run matrix `Air display`/`Fan display` cell into a calibrated scalar.
5. **Do not classify SAFFIRE `?-g` as microgravity.** Preserve explicit 1-g comparator data separately.
6. **Treat SAFFIRE MergeResult workbooks as indexes.** Their file IDs/timestamps/sizes/status are not image or sensor measurements. Original payloads are missing locally per the DoD documents.
7. **No model fit or extrapolation.** There are zero verified observations/outcomes; partial-gravity and safety claims are unsupported.
8. **Keep source data untouched.** No external files were downloaded and no `data/raw/` source was edited in this review.

## Issues resolved by this review

- README and mathematical-framework status text that said there was no completed audit/no NASA rows was stale after the initial audit. Both now link to the current audit and accurately state that raw rows exist but zero are verified.
- `scripts/build_psi_audit.py` previously replaced audit exports and `test_points.csv` silently. It now refuses when generated targets exist unless `--overwrite-generated` is provided. This guards future manual review/harmonised rows. During the follow-up BASS audit, only `bass_audit.csv` was regenerated through the focused loader; the full script and harmonised output were not run or overwritten.
- The BASS matrix candidate rule now requires a complete `(As Run Test #, Test #, Sample #)` key. This reclassifies eight setup/operational note fragments and one annotation row out of test candidates. The 121 complete keys match the PSI CSV; no unmatched complete key remains.
- The BASS key-count correction was regression-checked with four focused tests and the 130-row as-run matrix audit was regenerated without running the full audit builder or touching the harmonised table.
- The 13 selected BASS-II outcome-coding pilot observations were visually located on NASA/TM Appendix A pages 103–112 and checked for semantic agreement with their provisional codes. The AI-assisted check found no semantic mismatches; the source review log records human second review as pending, and no outcome labels were promoted.
- All 31 high-priority BASS-II review-queue rows were visually located and transcribed from their cited NASA/TM pages into a separate AI-assisted derivative. One pypdf text-layer truncation was identified and corrected only in that derivative for Bhattacharjee B17 (`reached` and `because`); raw extraction remains untouched. Human character-level sign-off remains pending. The phrase rules now recognize explicit observed flame/burn termination and spread wording as evidence that ignition occurred, while target-only “spread rate” text is not treated as an observed outcome. Tests were added and the rule-based draft sidecar regenerated; all annotations remain provisional pending independent review.
- Existing numeric unit conversions were checked: pressure factors, percent-to-fraction factor under explicit gas-basis gate, speed factors, pO2 product, and binary-mixture mass-fraction equation are mathematically consistent with their documented domains.

## Unresolved issues

- BASS oxygen scale; pressure basis; run ID grain and source-owner interpretation; calibrated flow-display interpretation; row-level outcome crosswalk. The prior count of nine unmatched matrix keys was a candidate-classification error, not nine identified additional tests.
- BASS-II 126 vs 129 and five-vs-six PI discrepancy; no documented explanation for whether counts differ by convention, repeats, exclusion, missing records, or version.
- Missing SAFFIRE sensor spreadsheets and image/video payloads; Saffire dimension label conflicts; `?-g` gravity meaning; outcome definitions.
- Current schema lacks robust variable-level provenance, distinct test/sample/repeat IDs, structured duplicate/gravity evidence/outcome adjudication, and time-series sidecar representation.
- Backend scientific routes are not implemented. The API contract is proposal only.
- Unit helpers need malformed-type validation at API boundary and stronger cross-module/boundary tests.

## Changes made

- Added `docs/scientific_review/independent_audit_review.md`.
- Added `docs/scientific_review/harmonisation_validation_report.md`.
- Added `docs/scientific_review/model_readiness_assessment.md`.
- Added `docs/scientific_review/mathematical_development_roadmap.md`.
- Added `docs/scientific_review/scientific_api_contract.md`.
- Added this decision log.
- Updated stale project status in `README.md` and `docs/mathematical_framework.md`.
- Added explicit overwrite protection to `scripts/build_psi_audit.py`.
- No raw data, harmonised rows, conversion formulas, or outcome labels were changed.

## Validation performed

- Bundled Python 3.12.14 `unittest` discovery: 17 tests passed.
- pytest is not installed in the active interpreter; no repository virtual environment was found; no packages were installed.
- Existing-output guard on audit builder was invoked without overwrite option; it refused before writing.
- Dataset inventory has 54 file entries and every `local_path` resolves. Source registry has 54 source entries; it does not use a local-path column. Raw tree was not modified.
- No commits or pushes were made.

## Outstanding actions

1. Resolve investigation-specific crosswalks and obtain missing PSI payloads before promoting any row.
2. Agree on a normalized core plus long-form measurement/provenance and time-series schema.
3. Add API input validation and cross-module tests before giving the AI teammate tools.
4. Reassess modelling readiness only after verified row and outcome counts are documented.
