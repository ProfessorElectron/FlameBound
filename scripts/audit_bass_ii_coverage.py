"""Summarize BASS-II source-field availability without interpreting outcomes."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

if __package__:
    from .reconcile_bass_ii import CSV_PATH, PI_TABLES, ROOT, read_source_rows
else:
    from reconcile_bass_ii import CSV_PATH, PI_TABLES, ROOT, read_source_rows


EXTRACTION_PATH = ROOT / "data/processed/audit/bass_ii_gas_observations_extraction.csv"
DEFAULT_OUTPUT = ROOT / "data/processed/audit/bass_ii_field_coverage.csv"
ABSENT_FROM_SOURCE = ("Total pressure", "Ambient temperature")


def _is_non_dash(text: str) -> bool:
    value = (text or "").strip()
    return bool(value) and not re.fullmatch(r"[-–—\s]+", value)


def build_coverage_rows(source_rows: list[dict[str, str]], appendix_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    groups: list[tuple[str, list[dict[str, str]], list[dict[str, str]]]] = [("ALL", source_rows, appendix_rows)]
    for pi, *_rest in PI_TABLES:
        groups.append((pi, [r for r in source_rows if r["PI"].strip() == pi],
                       [r for r in appendix_rows if r["pi"] == pi]))

    output: list[dict[str, str]] = []

    def add(scope: str, field: str, denominator: int, nonblank: int, note: str = "") -> None:
        output.append({
            "pi": scope,
            "field_or_metric": field,
            "denominator_rows": str(denominator),
            "nonblank_or_count": str(nonblank),
            "blank_or_not_applicable": str(max(0, denominator - nonblank)),
            "coverage_status": note or "raw syntactic availability only",
        })

    headers = list(source_rows[0]) if source_rows else []
    for pi, raw_group, appendix_group in groups:
        denominator = len(raw_group)
        for header in headers:
            nonblank = sum(bool(row.get(header, "").strip()) for row in raw_group)
            add(pi, f"PSI CSV: {header}", denominator, nonblank)

        matched = [r for r in appendix_group if r["appendix_row_status"] == "matched_text_layer"]
        add(pi, "Appendix A: matched PI/test identifiers", denominator, len(matched), "identifier match; not outcome validation")
        add(pi, "Appendix A: non-dash observation text", denominator,
            sum(_is_non_dash(r["appendix_observation_raw"]) for r in matched),
            "text present; not a coded or verified outcome")
        add(pi, "Appendix A: dash-only observation cells", denominator,
            sum(bool(r["appendix_observation_raw"].strip()) and not _is_non_dash(r["appendix_observation_raw"])
                for r in matched), "placeholder text retained; not interpreted")
        add(pi, "Appendix A: eight-token layout extractions", denominator,
            sum(r["appendix_gas_parse_status"] == "eight_tokens_unreviewed" for r in matched),
            "raw text tokens; not verified measurements")
        add(pi, "Appendix A: separated page-header artifacts", denominator,
            sum(bool(r["appendix_layout_artifact_raw"]) for r in matched),
            "layout artifacts preserved separately")
        add(pi, "Appendix A: identifiers absent from appendix", denominator,
            sum(r["appendix_row_status"] != "matched_text_layer" for r in appendix_group),
            "unmatched PSI row; source discrepancy")
        for absent in ABSENT_FROM_SOURCE:
            add(pi, f"PSI CSV schema: {absent}", denominator, 0, "field not present in source header")
    return output


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    rows = build_coverage_rows(read_source_rows(CSV_PATH), _read_csv(EXTRACTION_PATH))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"output={args.output.relative_to(ROOT) if args.output.is_relative_to(ROOT) else args.output}")
    print(f"coverage_records={len(rows)} source_rows={len(read_source_rows(CSV_PATH))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
