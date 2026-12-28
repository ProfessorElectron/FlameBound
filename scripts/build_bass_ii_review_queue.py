"""Build a source-review queue from BASS-II extraction and coding sidecars."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

if __package__:
    from .reconcile_bass_ii import ROOT
else:
    from reconcile_bass_ii import ROOT


EXTRACTION = ROOT / "data/processed/audit/bass_ii_gas_observations_extraction.csv"
CODING = ROOT / "data/processed/audit/bass_ii_outcome_coding_draft.csv"
DEFAULT_OUTPUT = ROOT / "data/processed/audit/bass_ii_outcome_review_queue.csv"

CODE_FIELDS = (
    "ignition_result", "spread_evidence", "spread_extent", "blowoff_evidence", "termination_event"
)


def prioritize_row(source: dict[str, str], coding: dict[str, str]) -> dict[str, str]:
    reasons: list[str] = []
    if source["appendix_row_status"] != "matched_text_layer":
        reasons.append("source_identifier_not_found_in_appendix")
    if source.get("appendix_layout_artifact_raw", ""):
        reasons.append("repeated_table_header_separated_at_page_break")
    if any(coding.get(name) == "ambiguous" for name in CODE_FIELDS):
        reasons.append("ambiguous_rule_mapping")
    if "|" in coding.get("termination_event", ""):
        reasons.append("multiple_termination_events_or_interventions")
    if any(marker in source.get("appendix_observation_raw", "").casefold()
           for marker in ("camera", "signal", "cable", "power failed", "out of contact")):
        reasons.append("instrument_or_recording_issue_in_note")
    if not reasons:
        reasons.append("routine_source_transcription_and_code_check")

    return {
        "pi": source["pi"],
        "test_id": source["test_id"],
        "psi_csv_line": source["psi_csv_line"],
        "report_printed_page": source["report_printed_page"],
        "review_priority": (
            "critical" if source["appendix_row_status"] != "matched_text_layer"
            else "high" if reasons[0] != "routine_source_transcription_and_code_check"
            else "standard"
        ),
        "review_reasons": "|".join(reasons),
        "manual_review_status": "pending_for_all_rows",
        "source_text_status": source["text_extraction_review_status"],
        "layout_artifact_status": source.get("layout_artifact_status", ""),
        "appendix_observation_raw": source.get("appendix_observation_raw", ""),
        **{name: coding.get(name, "") for name in CODE_FIELDS},
        "coding_status": coding["coding_status"],
    }


def build_review_queue(extraction_rows: list[dict[str, str]], coding_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    coded = {(row["pi"], row["test_id"]): row for row in coding_rows}
    output = []
    for source in extraction_rows:
        key = (source["pi"], source["test_id"])
        if key not in coded:
            raise ValueError(f"Missing coding-sidecar row for {key}")
        output.append(prioritize_row(source, coded[key]))
    order = {"critical": 0, "high": 1, "standard": 2}
    return sorted(output, key=lambda row: (order[row["review_priority"]], int(row["psi_csv_line"])))


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    rows = build_review_queue(_read_csv(EXTRACTION), _read_csv(CODING))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    critical = sum(row["review_priority"] == "critical" for row in rows)
    high = sum(row["review_priority"] == "high" for row in rows)
    print(f"output={args.output.relative_to(ROOT) if args.output.is_relative_to(ROOT) else args.output}")
    print(f"rows={len(rows)} critical={critical} high_priority={high} standard_priority={len(rows)-critical-high} all_pending=True")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
