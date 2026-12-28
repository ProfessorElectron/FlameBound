# BASS-II Source Data Coverage and Analysis Readiness

**Scope:** The locally collected PSI-25 BASS-II experimental CSV (129 body rows) and NASA/TM-20210011385 Appendix A (printed pp. 103–113). The current NASA PSI-25 Version 4 table displays 129 data rows with the same PI/test IDs; its paginator's 130 includes the header. Counts below describe only the local file's source-field presence and extraction coverage. They do not validate measurements, define independent experimental units, or describe outcome frequencies.

## Reproduce

```powershell
python -B scripts/audit_bass_ii_coverage.py
```

The script writes `data/processed/audit/bass_ii_field_coverage.csv`, with raw PSI CSV field availability by PI and overall, plus Appendix matching and extraction counts. Blank-cell counts use whitespace-only absence. Strings such as `none`, `----`, `failed`, `+OR`, numeric ranges, and notes remain nonblank source strings.

## PSI CSV field availability

The collected CSV has 129 rows and 17 fields. Its 19 blank cells are limited to:

| Raw field | Nonblank | Blank | Interpretation limit |
|---|---:|---:|---|
| `Fan display` | 116 | 13 | Often a sequence/settings string; presence is not a calibrated scalar velocity. |
| `Air display` | 125 | 4 | Display values can vary within a row; presence is not a normalized flow value. |
| `Final CO2 % by vol` | 128 | 1 | Raw field completeness only; no validation of reading or comparability. |
| `Final CO (ppm)` | 128 | 1 | Raw field completeness only; off-scale and unusual values remain source strings. |

The source header has no row-level total-pressure or ambient-temperature field. Oxygen partial pressure therefore cannot be calculated for an individual BASS-II row from this table. A nominal or study-level condition must not be copied onto every test.

## PI-level Appendix A coverage

| PI | PSI rows | Appendix IDs matched | Rows absent from Appendix | Non-dash observation text | Dash-only observation | Eight-token gas text groups |
|---|---:|---:|---:|---:|---:|---:|
| Bhattacharjee | 22 | 22 | 0 | 22 | 0 | 22 |
| Ferkul | 4 | 4 | 0 | 4 | 0 | 4 |
| Fernandez-Pello | 27 | 27 | 0 | 27 | 0 | 27 |
| Miller | 20 | 20 | 0 | 20 | 0 | 20 |
| Olson | 27 | 24 | 3 | 23 | 1 | 24 |
| T’ien | 29 | 29 | 0 | 29 | 0 | 29 |
| **Total** | **129** | **126** | **3** | **125** | **1** | **126** |

The three local identifiers absent from the report appendix are Olson O20–O22. One matched Appendix A observation cell is dash-only. All 126 matched rows yielded eight text tokens in the gas-column extraction, but this count includes placeholders and nonnumeric strings. Five repeated table-header artifacts are separately recorded. The extraction is still unreviewed text, not validated measurements or complete experimental records.

## Analysis readiness

- The PSI CSV does not provide the row-level total pressure and ambient temperature needed for oxygen partial pressure or comparable atmospheric state reconstruction.
- `Fan display` and `Air display` are heterogeneous display strings. A scalar flow speed requires documented row-level interpretation and calibration, not just a nonblank cell.
- Appendix tables are PI-specific and include different materials, flow configurations, and test sequences. Pooling rows without a PI/apparatus model risks treating unlike trials as exchangeable.
- The observation coding sidecar is provisional and rule-based. It is useful for review triage only; do not use its category counts as experimental prevalence or model targets.
- No BASS-II row is ready to be promoted to the verified harmonised dataset on the basis of this coverage audit.

## Current artifacts

- `data/processed/audit/bass_ii_field_coverage.csv`: reproducible coverage counts.
- `data/processed/audit/bass_ii_gas_observations_extraction.csv`: raw PSI and unreviewed Appendix text kept in separate columns.
- `data/processed/audit/bass_ii_outcome_coding_draft.csv`: provisional phrase-rule annotations, not analysis-ready outcomes.
- `data/processed/audit/bass_ii_outcome_review_queue.csv`: worklist for source and coding review.
