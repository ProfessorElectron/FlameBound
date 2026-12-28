# BASS-II PSI Table to NASA/TM Identifier Reconciliation

**Scope:** Compare the principal-investigator (PI) and `Test #` identifiers in the PSI-25 BASS-II experimental CSV with the PI test matrices in NASA/TM-20210011385, Appendix A.

**Status:** Identifier crosswalk complete for the local 129-row CSV and NASA/TM Appendix A. The live NASA PSI-25 Version 4 table was checked across both pages: its 130-item paginator counts the header row, and its 129 data-row identifiers match the local CSV. Three Olson identifiers in the PSI table are absent from the 2021 report appendix. The cause of the report/table count difference remains unknown. No source row has been added or changed, and no outcome is validated by this crosswalk.

## Sources and method

The PSI source table is `data/raw/nasa_psi/BASS_II/experimental_tables/PSI-25_Experimental table_BASS-II.csv`. It has 129 body rows. The comparison document is `data/raw/nasa_psi/BASS_II/science_documents/TM-20210011385.pdf`. Appendix A contains six PI tables on printed pages 103–113:

| Appendix table | PI | Printed pages |
|---|---|---:|
| A.1 | Bhattacharjee | 103–104 |
| A.2 | Ferkul | 105 |
| A.3 | Fernandez-Pello | 106–107 |
| A.4 | Miller | 108–109 |
| A.5 | Olson | 110–111 |
| A.6 | T'ien | 112–113 |

The crosswalk key is `(PI, Test #)`, compared case-insensitively after trimming surrounding whitespace. `Sample #` is retained as a separate source field and is not used to combine or split test records. Appendix identifiers are extracted from the corresponding PI table pages using the PDF text layer. The reproducible command is:

```powershell
python -B scripts/reconcile_bass_ii.py
```

It writes one crosswalk row per PSI CSV row to `data/processed/audit/bass_ii_report_crosswalk.csv`, including the CSV line, PI, test ID, Appendix table, printed report page (when matched), and match status. It does not alter either source file or export experimental measurements.

## Results

| PI | PSI CSV rows | Distinct Appendix A identifiers | Matched CSV rows |
|---|---:|---:|---:|
| Bhattacharjee | 22 | 22 | 22 |
| Ferkul | 4 | 4 | 4 |
| Fernandez-Pello | 27 | 27 | 27 |
| Miller | 20 | 20 | 20 |
| Olson | 27 | 24 | 24 |
| T'ien | 29 | 29 | 29 |
| **Total** | **129** | **126** | **126** |

All 129 PSI rows have a distinct `(PI, Test #)` key. The 126 Appendix A identifiers match 126 PSI rows. The only PSI identifiers not found in the corresponding Appendix A table are:

| PSI CSV line | PI | Test # | Date in PSI CSV | GMT in PSI CSV |
|---:|---|---|---|---:|
| 72 | Olson | O20 | 2/26/2016 | 57 |
| 73 | Olson | O21 | 2/26/2016 | 57 |
| 74 | Olson | O22 | 2/26/2016 | 57 |

The three rows are present in the collected PSI-25 CSV and in NASA's current PSI-25 Version 4 experimental table, but have no `O20`, `O21`, or `O22` identifier in the extracted text for NASA/TM Appendix A. The live table shows 129 data rows matching the local CSV; its paginator displays 130 because it counts the column-header row. The report summary states that 126 tests were conducted, matching the 126 identifiers listed across the six Appendix A PI tables. The report's summary text also says “five” PIs, while Appendix A names six PI tables. The available sources do not establish why the report omits O20–O22 or how its summary count was defined; no cause is inferred.

## Variable and comparability findings

- The report's PI-specific Appendix A matrices provide a direct source for the test identifiers and include flow displays, gas readings, and free-text observations. The PSI CSV and Appendix A therefore support a test-ID crosswalk, but the crosswalk alone does not establish a common outcome definition.
- The PSI CSV has initial and final O2 and CO2 values labeled as volume percent, and initial and final CO values labeled ppm. Keep initial and final fields separate. Do not silently reinterpret reported values as mole fractions or combine readings from different PI tables.
- `Air display` and `Fan display` may contain sequences and narrative text. They cannot be reduced to a single steady flow speed without a row-specific interpretation. The report describes the air-velocity display unit, but that does not make every multi-setting cell a scalar condition.
- The PSI CSV has no row-level total-pressure field. Do not assign a nominal study pressure to a test or calculate row-specific oxygen partial pressure from this table.
- The Appendix A observations describe outcomes in free text. Turning them into labels such as sustained spread, extinction, or blowoff requires a documented coding rubric and review; this crosswalk does not create those labels.
- Missing or unusual values such as `none`, `video`, blanks, and negative CO readings remain source values. They are not imputed, recoded, or treated as failed tests here.

## Appendix A text extraction

An initial extraction aid now associates each PSI row with the corresponding Appendix A row where an identifier was found. Run it with:

```powershell
python -B scripts/extract_bass_ii_appendix.py
```

The output is `data/processed/audit/bass_ii_gas_observations_extraction.csv` (129 rows). It retains the six PSI CSV gas fields under their original labels and records the eight Appendix A gas cells separately as raw text, together with PI/test ID, printed page, and observation text recovered from the PDF layout. The current extraction found 126 Appendix A row anchors and 126 observation excerpts; O20–O22 remain absent. Five repeated table-header fragments detected at page breaks are retained in separate layout-artifact fields rather than appended to observation text. Dash-only observation cells are retained as text. No units, qualifiers, missing values, or outcomes are normalized or inferred.

The Appendix values and comments are marked `unreviewed_pypdf_layout_text`; eight token sequences are marked `eight_tokens_unreviewed`. pypdf reports rotated text during extraction. The extraction remains a transcription aid, not a curated or fully verified dataset. The PSI values and Appendix values remain separate even where fields appear to overlap. A human reviewer should check row alignment, cell order, wrapped observations, and raw spellings against the source PDF before scientific analysis or final outcome coding.

## AI-assisted page-render check

The Appendix A pages (printed pp. 103–113) were rendered from the local NASA/TM PDF and compared with the keyed extraction. The row identifiers and eight gas-column positions appeared aligned for all 126 matched rows. The three unmatched PSI rows (Olson O20–O22) remain absent from Appendix A. This check supports row alignment only; it is AI-assisted and does not count as independent human sign-off. Observation text was not checked character by character. The separate pilot below contains provisional labels only.

The review log is `data/processed/audit/bass_ii_appendix_visual_review.csv`. Ten raw gas tokens contain an en dash where the rendered PDF shows a minus sign: B4, B21, B22, M10, O2, T25, T26, T27, T28a, and T29 (initial CO). The extraction retains the PDF text-layer character rather than replacing it. A human reviewer should confirm these glyphs and the comments before any field is treated as a verified transcription.

An exploratory independent coding pass with local Ollama `qwen3:4b` was also attempted on the 13-row pilot. The full response was truncated at its generation limit; a compact batch did not return the expected JSON schema. No complete second-coder output was retained, and no agreement statistic or independent coding result is claimed. This remains an open review task.

## Research interpretation and next validation

This reconciliation establishes that the current NASA PSI table and the local CSV contain the same 129 PI/test identifiers. It does not resolve the difference between the 129 PSI records and 126 report Appendix A identifiers. The three Olson IDs are present in both the current PSI table and local CSV but absent from the report appendix. It would be inaccurate to conclude from the available sources that these are duplicate tests, invalid tests, or post-report additions.

The conservative draft [outcome-coding rubric](bass_ii_outcome_coding_rubric.md) has been piloted on 13 deliberately selected notes and applied in a rule-based first pass to all 129 PSI rows. The resulting [draft sidecar](../../data/processed/audit/bass_ii_outcome_coding_draft.csv) has 126 provisional Appendix A annotations; the three absent Olson IDs remain uncoded. The [review queue](../../data/processed/audit/bass_ii_outcome_review_queue.csv) puts those unmatched IDs first, followed by ambiguous and artifact-affected cases. These are annotations of unreviewed extracted text, not verified outcomes or scientific frequency estimates. They remain outside the harmonised table. Pressure and unobserved values must stay missing.

**Pilot source-page check:** The 13 selected pilot observations were compared with rendered NASA/TM Appendix A pages 103–112. The source text was located for all 13 rows, including the dash-only Olson O6 cell. This AI-assisted visual check found no semantic mismatch with the provisional pilot codes; it is not an independent second coder and does not constitute human sign-off. The row-by-row check and remaining second-review status are recorded in [`bass_ii_pilot_source_review.csv`](../../data/processed/audit/bass_ii_pilot_source_review.csv). The source wording and labels remain provisional, and no label was promoted to the harmonised table.

**High-priority source-page check:** All 31 rows marked `high` in the review queue were visually located by PI/test ID on their cited NASA/TM Appendix A pages. No material row/observation mismatch was spotted. The pypdf text layer visibly drops leading characters in two words in Bhattacharjee B17 (`reached`, `because`); the raw extraction was left unchanged, and the separate [31-row AI-assisted visual transcription](../../data/processed/audit/bass_ii_high_priority_transcriptions.csv) restores those words. The [31-row source-review log](../../data/processed/audit/bass_ii_high_priority_source_review.csv) links the checks to the transcription sidecar. Human character-level sign-off and independent second coding remain pending. The rule-based draft under-coded explicit observed-flame evidence in some rows (for example, notes describing a stable burn, flame termination, or positive blowoff); the phrase rules and tests were updated, and the provisional sidecar regenerated. All annotations remain unverified and outside the harmonised dataset.

## Evidence locations

- NASA/TM-20210011385, printed p. 3: report summary states 126 tests and describes the number of PIs as five.
- NASA/TM-20210011385, printed pp. 103–113: six PI-specific test matrices.
- NASA PSI-25 Version 4 page: the live table was checked across both pages; its displayed 130-item pagination includes the header row, and the 129 data-row identifiers match the local CSV.
- PSI-25 CSV, lines 72–74: unmatched Olson IDs O20–O22.
- `data/processed/audit/bass_ii_report_crosswalk.csv`: complete 129-row identifier crosswalk.
- `data/processed/audit/bass_ii_gas_observations_extraction.csv`: 129-row unreviewed Appendix A layout-text extraction aid.
- `data/processed/audit/bass_ii_appendix_visual_review.csv`: 129-row AI-assisted row/gas-column alignment log; requires human sign-off.
- `docs/scientific_review/bass_ii_outcome_coding_rubric.md`: draft multi-dimension coding rules; no rows coded.
- `data/processed/audit/bass_ii_outcome_coding_pilot.csv`: 13-row provisional AI-assisted rubric pilot; no labels promoted to harmonised data.
- `data/processed/audit/bass_ii_outcome_coding_draft.csv`: 129-row rule-based draft sidecar; all matched labels remain provisional.
- `data/processed/audit/bass_ii_outcome_review_queue.csv`: prioritized 129-row review worklist; all rows remain pending.
- `data/processed/audit/bass_ii_high_priority_source_review.csv`: 31 visually checked high-priority source rows; exact transcription and independent review remain pending.
- `data/processed/audit/bass_ii_high_priority_transcriptions.csv`: AI-assisted visual transcription of the 31 high-priority observations; human character-level sign-off remains pending.
- `data/processed/audit/bass_ii_pilot_source_review.csv`: 13-row pilot source-page check; human second review remains pending.
- `data/processed/audit/bass_ii_field_coverage.csv`: raw field availability and Appendix extraction counts.
- `docs/scientific_review/bass_ii_data_coverage.md`: interpretation and modeling-readiness limits.

