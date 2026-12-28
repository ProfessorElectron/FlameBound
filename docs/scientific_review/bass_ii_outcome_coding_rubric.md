# BASS-II Appendix A Observation Coding Rubric

**Status:** Draft operational rubric for BASS-II NASA/TM-20210011385 Appendix A observations. It defines a conservative way to represent what the note says; it is not a physical model or a claim that the report's wording has been independently validated.

**Source scope:** PI-specific test matrices, printed pp. 103–113, especially the final “Test observations and anomalies” column. The observation text is currently an automated layout extraction. Do not apply this rubric to extracted comments until the exact row and text have been checked against the source page.

## Unit of coding

Code one Appendix A row identified by `(PI, Test #)`. Keep the PI and test ID in every record. A row may summarize multiple flow settings, ignition attempts, or events; it is not necessarily one steady-state condition. Retain the original observation string and printed page unchanged. Do not use the PSI gas values, flow display, or planned procedure to fill in an outcome that the observation does not state.

## Code dimensions

Use independent fields rather than forcing every note into one mutually exclusive outcome. A note can state that spread occurred and later describe extinction, for example.

| Field | Allowed values | Coding rule |
|---|---|---|
| `ignition_result` | `ignition_established_reported`, `brief_or_unsustained_ignition_reported`, `explicit_no_ignition_reported`, `ambiguous`, `not_reported` | Separate stated ignition or observed burning, a brief or unsustained attempt, and an explicit no-ignition statement. Explicit observed burning, spread, positive blowoff, or an actual flame-termination event establishes that a flame existed, but does not by itself establish sample spread. A statement of a target or limiting spread rate without an observed event is not evidence of ignition. An attempted ignition that would not sustain is not automatically `explicit_no_ignition_reported`. |
| `spread_evidence` | `spread_reported`, `no_spread_reported`, `limited_to_igniter_region_reported`, `ambiguous`, `not_reported` | Require explicit spread or explicit failure to spread. “Burned,” “steady flame,” “extinguished,” or “blowoff” alone does not establish whether flame propagated along the sample. Text that only says spread did not pass the igniter region gets its own limited-evidence code. |
| `spread_extent` | `partial_sample_reported`, `full_sample_reported`, `not_beyond_igniter_reported`, `extent_unspecified`, `not_applicable`, `ambiguous`, `not_reported` | Use partial/full only when the note states the extent. Do not infer full spread from “steady burn,” burn time, or a sensor reading. |
| `blowoff_evidence` | `blowoff_reported`, `blowoff_explicitly_not_reported`, `ambiguous`, `not_reported` | Capture an explicit blowoff statement or explicit denial separately from other termination events. Silence is `not_reported`, not evidence that blowoff did not occur. |
| `termination_event` | `self_extinction_reported`, `extinction_reported_unspecified`, `blowoff_reported`, `operator_intervention_reported`, `still_burning_at_end_reported`, `other_event_reported`, `ambiguous`, `not_reported` | Record only the event described. Multiple events may be recorded in source order. `operator_intervention_reported` means intervention is stated; it does not assign causal responsibility for extinction unless the source explicitly connects the two. |
| `event_sequence_raw` | Exact source text or blank pending transcription | Preserve event order, multiple attempts, and qualifications. Do not rewrite a sequence as one final class. |
| `coding_status` | `explicit_text_coded`, `ambiguous_text`, `not_reported`, `not_checked` | This describes how well the text maps to these fields, not confidence in the physical result. |
| `coder_note` | Short explanation | Explain ambiguity, multiple events, or why a tempting inference was not made. |

For dimensions where the source says nothing, use `not_reported`; do not use `no_*_reported`. `ambiguous` means the text exists but supports competing readings. `not_applicable` is limited to a logically inapplicable field, such as spread extent when no ignition was reported; if ignition status is unclear, leave extent `ambiguous` or `not_reported` instead.

## Event and mechanism separation

- “Extinguished” supports an extinction event. It does not by itself establish self-extinction, a flow-induced cause, or failure to spread.
- “Went out on its own” supports `self_extinction_reported`; retain the stated flow context but do not infer an extinction boundary.
- “Blowoff” supports `blowoff_reported`. Do not convert it to no ignition or no spread unless the note states those facts separately.
- If an operator changed or stopped flow, record that intervention and sequence. Do not say the intervention caused extinction unless the source explicitly makes that connection.
- A note may contain repeated attempts, different fan settings, or contradictory episodes. Preserve the sequence and use multiple event values; do not select a representative episode without a documented rule.
- A camera, power, sensor, or communications problem is a measurement/recording limitation. It is not a combustion outcome.

## Conservative examples from the report

These examples illustrate the mapping only. The extracted wording still requires source-page transcription review.

| Source row | What the note supports | What must remain uncoded |
|---|---|---|
| Bhattacharjee B1, p. 103 | Ignition reported; partial spread reported; an operator flow change and subsequent extinction are both described. | Do not claim the flow change caused extinction or assign an extinction limit. |
| Bhattacharjee B14, p. 103 | Brief ignition and extinction are reported. | Do not code `no_spread_reported`; the note does not explicitly state that no spread occurred. |
| Fernandez-Pello P3b, p. 107 | Spread observations and an equipment/power issue are described. | Do not turn the listed pot settings into a spread rate or treat the recording issue as a flame outcome. |
| Olson O7, p. 111 | Blowoff is explicitly reported. | Do not infer ignition failure or classify the whole test as no spread. |
| Miller M19, p. 109 | The note reports burning over decreasing flow conditions and that it went out at a stated setting. | Do not infer a limiting flow or call this sustained spread without explicit propagation wording. |

## Relationship to the current harmonised schema

The current `outcome_label` field is too coarse to safely collapse ignition, propagation, and termination into one category. Do not populate it from this rubric yet. Keep coded dimensions in a BASS-II review sidecar until the team approves an event representation and decides how (or whether) to map it into the cross-investigation schema. In particular, do not equate `extinction`, `blow_off`, and `ignition_failure` with one another.

Do not derive spread rate, limiting velocity, extinction boundary, or predictive labels from qualitative notes. Keep numeric measurements and their definitions in separate fields with independent source locators.

## Pilot annotation

The draft rubric has been trialed on 13 deliberately selected notes in `data/processed/audit/bass_ii_outcome_coding_pilot.csv`. The selection spans explicit spread, explicit no-spread, brief/unsustained or absent ignition, blowoff, self-extinction, operator intervention, an equipment-only note, and a dash-only cell. It is a coverage sample chosen to exercise categories, not a random or representative sample; its counts must not be interpreted as outcome frequencies.

Every pilot row is marked `provisional_ai_pilot_not_verified`, and the source string is marked `unreviewed_pypdf_layout_text`. Ferkul F2 is coded as ambiguous for ignition result because the note reports an attempt and a flame that would not sustain but does not establish whether a flame was briefly established. No pilot labels are written to the harmonised dataset. Five repeated table-header fragments were found in the broader extraction and separated into layout-artifact fields; the pilot source strings are retained independently and should be checked before final coding.

A deterministic explicit-phrase first pass has been run over all 129 PSI rows and saved as `data/processed/audit/bass_ii_outcome_coding_draft.csv`. It produced provisional codes for the 126 Appendix A matches and left O20–O22 uncoded because no Appendix row was found. An audit caught and corrected missed verb forms (“spreads halfway”), attempted-ignition ambiguity, blowoff negation, and text that says a flame went out before passing the igniter. The phrase rules match all coded dimensions in the 13-case pilot, but this is a consistency check against the same draft rubric, not independent validation. Treat category counts in that file as counts of provisional annotations only, never as scientific outcome frequencies. The rules deliberately abstain when a cue is not explicit; they may miss paraphrases and should not replace row-level review.

`data/processed/audit/bass_ii_outcome_review_queue.csv` orders the 129 rows for later source review: `critical` for IDs absent from Appendix A, `high` for ambiguous/multi-event/layout-artifact or recording-issue notes, and `standard` for the remaining routine checks. Every row is still marked pending. Priority is a workflow aid, not a scientific quality score.

## Review procedure

1. Check the PI/test ID and observation cell against the rendered Appendix A page.
2. Transcribe the observation exactly and retain its printed page.
3. Code each dimension independently using explicit wording only.
4. Record all events in source order and note source ambiguity without resolving it by assumption.
5. Keep unsupported fields blank or `not_reported`; never treat missing wording as a negative result.
6. Use the review queue to check the provisional full-pass sidecar against source pages; have a second person double-code a sample and adjudicate disagreements before accepting any labels as verified. Store both initial decisions and adjudication.

No BASS-II outcomes have been coded into the harmonised dataset under this draft rubric.
