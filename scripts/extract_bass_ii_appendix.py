"""Export raw PSI-25 gas cells with keyed Appendix A observation excerpts.

The NASA/TM excerpt uses pypdf's layout text extraction. It is an unreviewed
transcription aid, not a verified digital table. No values are normalized.
"""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path
from typing import Any

from pypdf import PdfReader

if __package__:
    from .reconcile_bass_ii import CSV_PATH, PDF_PATH, PI_TABLES, ROOT, read_source_rows
else:  # Support direct `python scripts/extract_bass_ii_appendix.py` execution.
    from reconcile_bass_ii import CSV_PATH, PDF_PATH, PI_TABLES, ROOT, read_source_rows


DEFAULT_OUTPUT = ROOT / "data/processed/audit/bass_ii_gas_observations_extraction.csv"
ID_COLUMN_MAX_CHAR = 130

GAS_COLUMNS = (
    ("calibrated_initial_o2_vol_percent_raw", "Calibrated  initial O2 % by vol "),
    ("calibrated_final_o2_vol_percent_raw", "Calibrated final O2 % by vol"),
    ("initial_co2_vol_percent_raw", "Initial CO2 % by vol"),
    ("final_co2_vol_percent_raw", "Final CO2 % by vol"),
    ("initial_co_ppm_raw", "Initial CO (ppm)"),
    ("final_co_ppm_raw", "Final CO (ppm)"),
)
APPENDIX_GAS_COLUMNS = (
    "appendix_calibrated_initial_o2_vol_percent_raw",
    "appendix_calibrated_final_o2_vol_percent_raw",
    "appendix_initial_o2_vol_percent_raw",
    "appendix_final_o2_vol_percent_raw",
    "appendix_initial_co2_vol_percent_raw",
    "appendix_final_co2_vol_percent_raw",
    "appendix_initial_co_ppm_raw",
    "appendix_final_co_ppm_raw",
)


def _find_test_id(line: str, expected_ids: set[str]) -> str | None:
    for test_id in sorted(expected_ids, key=len, reverse=True):
        match = re.search(rf"(?<!\w){re.escape(test_id)}(?!\w)", line, re.IGNORECASE)
        if match and match.start() < ID_COLUMN_MAX_CHAR:
            return test_id
    return None


_GAS_TOKEN = re.compile(
    r"(?:(?:[<>]=?)?[+\-–—�]?\d+(?:\.\d+)?|[-—]+|\+?OR|OVER|NA|NONE|FAILED)\Z",
    re.IGNORECASE,
)


def _alignment_value(value: str) -> str:
    """Normalize only for finding the corresponding eight-cell sequence."""
    text = value.strip().casefold().replace("−", "-").replace("–", "-").replace("�", "-")
    if text in {"", "none", "na", "failed", "-", "--", "---", "----", "-----", "------"}:
        return "missing"
    if text in {"+or", "or", "over"}:
        return "overrange"
    try:
        return f"number:{float(text):.12g}"
    except ValueError:
        return text


def _gas_tail(line: str, source_values: tuple[str, ...] = ()) -> tuple[list[str], int | None]:
    """Locate eight report gas cells, using PSI overlap only to resolve layout ambiguity."""
    tokens = list(re.finditer(r"\S+", line))
    candidates = []
    for start in range(len(tokens) - 8, -1, -1):
        group = tokens[start:start + 8]
        if len(group) == 8 and group[0].start() >= ID_COLUMN_MAX_CHAR and all(
            _GAS_TOKEN.fullmatch(item.group(0)) for item in group
        ):
            raw_values = [item.group(0) for item in group]
            # The PSI CSV overlaps Appendix A at calibrated O2, CO2, and CO cells.
            report_indices = (0, 1, 4, 5, 6, 7)
            score = 0
            if len(source_values) == 6:
                score = sum(
                    _alignment_value(raw_values[report_index]) == _alignment_value(source_values[source_index])
                    for source_index, report_index in enumerate(report_indices)
                    if source_values[source_index].strip()
                )
            candidates.append((score, start, raw_values, group[-1].end()))
    if not candidates:
        return [], None
    best_score = max(item[0] for item in candidates)
    # On a tie, retain the rightmost plausible sequence and its raw spellings.
    _score, _start, raw_values, end = max((item for item in candidates if item[0] == best_score), key=lambda item: item[1])
    while end < len(line) and line[end].isspace():
        end += 1
    return raw_values, end


def extract_observations_from_lines(
    page_lines: list[tuple[int, str]], expected_ids: set[str],
    source_gas_by_id: dict[str, tuple[str, ...]] | None = None,
    fallback_observation_start: int = 390,
) -> dict[str, dict[str, Any]]:
    """Extract each keyed observation column and wrapped continuation lines."""
    anchors: list[tuple[int, int, str, int | None, list[str]]] = []
    for index, (printed_page, line) in enumerate(page_lines):
        test_id = _find_test_id(line, expected_ids)
        if test_id is not None:
            gas_tokens, observation_start = _gas_tail(line, (source_gas_by_id or {}).get(test_id.casefold(), ()))
            if not gas_tokens:
                chunks = re.split(r"\s{2,}", line.strip())
                last_chunk = chunks[-1] if chunks else ""
                candidate = line.rfind(last_chunk) if last_chunk else fallback_observation_start
                if (candidate >= ID_COLUMN_MAX_CHAR
                        and not re.fullmatch(r"(?:[-+]?\d+(?:\.\d+)?|[-—]+|NA)", last_chunk, re.IGNORECASE)):
                    observation_start = candidate
            anchors.append((index, printed_page, test_id, observation_start, gas_tokens))

    by_id: dict[str, dict[str, Any]] = {}
    for anchor_index, (line_index, printed_page, test_id, candidate_start, gas_tokens) in enumerate(anchors):
        key = test_id.casefold()
        if key in by_id:
            raise ValueError(f"Appendix table contains more than one row anchor for {test_id}")
        observation_start = candidate_start
        end = anchors[anchor_index + 1][0] if anchor_index + 1 < len(anchors) else len(page_lines)
        excerpts: list[str] = []
        excerpt_pages: list[int] = []
        layout_artifacts: list[str] = []
        artifact_pages: list[int] = []
        in_repeated_header = False
        for page, line in page_lines[line_index:end]:
            excerpt = line[observation_start:].strip() if observation_start is not None else ""
            if excerpt:
                if re.search(r"observations and anomalies", excerpt, re.IGNORECASE):
                    in_repeated_header = True
                if in_repeated_header:
                    layout_artifacts.append(excerpt)
                    artifact_pages.append(page)
                    continue
                excerpts.append(excerpt)
                excerpt_pages.append(page)
        by_id[key] = {
            "test_id": test_id,
            "report_printed_page": printed_page,
            "observation_pages": ",".join(map(str, sorted(set(excerpt_pages)))),
            "appendix_observation_raw": "\n".join(excerpts),
            "layout_artifact_pages": ",".join(map(str, sorted(set(artifact_pages)))),
            "appendix_layout_artifact_raw": "\n".join(layout_artifacts),
            "appendix_gas_raw_tokens": gas_tokens,
        }
    return by_id


def extract_appendix_observations(pdf_path: Path = PDF_PATH) -> dict[tuple[str, str], dict[str, Any]]:
    reader = PdfReader(str(pdf_path))
    result: dict[tuple[str, str], dict[str, Any]] = {}
    source_rows = read_source_rows()
    source_gas_keys = tuple(source_name for _name, source_name in GAS_COLUMNS)
    for pi, prefix, _table, first_page, last_page in PI_TABLES:
        page_lines: list[tuple[int, str]] = []
        expected_ids: set[str] = set()
        source_gas_by_id = {
            row["Test #"].strip().casefold(): tuple(row[name].strip() for name in source_gas_keys)
            for row in source_rows if row["PI"].strip() == pi
        }
        pattern = re.compile(rf"(?<!\w){re.escape(prefix)}\d+[a-z]?(?!\w)", re.IGNORECASE)
        for printed_page in range(first_page, last_page + 1):
            page = reader.pages[printed_page + 7]
            layout = page.extract_text(extraction_mode="layout") or ""
            lines = layout.splitlines()
            page_lines.extend((printed_page, line) for line in lines)
            # Include every ID token on this PI's table page as an anchor candidate.
            for line in lines:
                for match in pattern.finditer(line):
                    if match.start() < ID_COLUMN_MAX_CHAR:
                        expected_ids.add(match.group(0))

        observations = extract_observations_from_lines(page_lines, expected_ids, source_gas_by_id)
        for key, record in observations.items():
            result[(pi, key)] = record
    return result


def build_extraction(rows: list[dict[str, str]], appendix: dict[tuple[str, str], dict[str, Any]]) -> list[dict[str, str]]:
    output = []
    for csv_line, source in enumerate(rows, start=2):
        pi = source["PI"].strip()
        test_id = source["Test #"].strip()
        appendix_row = appendix.get((pi, test_id.casefold()))
        item = {
            "pi": pi,
            "test_id": test_id,
            "psi_csv_line": str(csv_line),
            "appendix_table": next(table for name, _prefix, table, *_pages in PI_TABLES if name == pi),
            "appendix_row_status": "matched_text_layer" if appendix_row else "not_found_in_appendix_a",
            "report_printed_page": str(appendix_row["report_printed_page"]) if appendix_row else "",
            "observation_printed_pages": appendix_row["observation_pages"] if appendix_row else "",
            "appendix_observation_raw": appendix_row["appendix_observation_raw"] if appendix_row else "",
            "appendix_layout_artifact_raw": appendix_row["appendix_layout_artifact_raw"] if appendix_row else "",
            "layout_artifact_printed_pages": appendix_row["layout_artifact_pages"] if appendix_row else "",
            "layout_artifact_status": (
                "repeated_table_header_separated" if appendix_row and appendix_row["appendix_layout_artifact_raw"]
                else "none_detected" if appendix_row else "not_present_in_appendix_a"
            ),
            "observation_extraction_status": (
                "captured_from_layout_text" if appendix_row and appendix_row["appendix_observation_raw"]
                else "blank_or_not_separated" if appendix_row else "not_present_in_appendix_a"
            ),
            "text_extraction_review_status": "unreviewed_pypdf_layout_text" if appendix_row else "not_present_in_appendix_a",
        }
        raw_tokens = appendix_row["appendix_gas_raw_tokens"] if appendix_row else []
        item["appendix_gas_parse_status"] = (
            "eight_tokens_unreviewed" if len(raw_tokens) == 8 else "unparsed_text_layout"
        )
        for index, name in enumerate(APPENDIX_GAS_COLUMNS):
            item[name] = raw_tokens[index] if len(raw_tokens) == 8 else ""
        for output_name, source_name in GAS_COLUMNS:
            item[output_name] = source.get(source_name, "")
        output.append(item)
    return output


def run(csv_path: Path = CSV_PATH, pdf_path: Path = PDF_PATH) -> list[dict[str, str]]:
    rows = read_source_rows(csv_path)
    appendix = extract_appendix_observations(pdf_path)
    return build_extraction(rows, appendix)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="output CSV path (default: data/processed/audit/bass_ii_gas_observations_extraction.csv)")
    args = parser.parse_args()
    rows = run()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0]) if rows else []
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    matched = sum(row["appendix_row_status"] == "matched_text_layer" for row in rows)
    observations = sum(bool(row["appendix_observation_raw"]) for row in rows)
    print(f"output={args.output.relative_to(ROOT) if args.output.is_relative_to(ROOT) else args.output}")
    print(f"psi_csv_rows={len(rows)} appendix_rows_text_matched={matched} raw_observation_excerpts={observations}")
    print("All appendix excerpts and gas tokens remain unreviewed; PSI CSV fields are retained separately.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
