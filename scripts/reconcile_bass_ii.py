"""Reconcile PSI-25 BASS-II test labels against NASA/TM Appendix A.

This audit compares only the principal-investigator and Test # identifiers.
It does not equate a table row with an independently verified experiment or
normalize any experimental values.
"""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter
from pathlib import Path
from typing import Any

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data/raw/nasa_psi/BASS_II/experimental_tables/PSI-25_Experimental table_BASS-II.csv"
PDF_PATH = ROOT / "data/raw/nasa_psi/BASS_II/science_documents/TM-20210011385.pdf"
DEFAULT_OUTPUT = ROOT / "data/processed/audit/bass_ii_report_crosswalk.csv"

# Appendix A tables and their printed page ranges in NASA/TM-20210011385.
PI_TABLES = (
    ("Bhattacharjee", "B", "A.1", 103, 104),
    ("Ferkul", "F", "A.2", 105, 105),
    ("Fernandez-Pello", "P", "A.3", 106, 107),
    ("Miller", "M", "A.4", 108, 109),
    ("Olson", "O", "A.5", 110, 111),
    ("T'ien", "T", "A.6", 112, 113),
)


def extract_appendix_ids(pdf_path: Path = PDF_PATH) -> tuple[dict[str, set[str]], dict[tuple[str, str], list[int]]]:
    """Extract identifier tokens from each PI's Appendix A table pages."""
    reader = PdfReader(str(pdf_path))
    text_pages = [page.extract_text() or "" for page in reader.pages]
    ids_by_pi: dict[str, set[str]] = {}
    pages_by_id: dict[tuple[str, str], list[int]] = {}

    for pi, prefix, table, first_printed, last_printed in PI_TABLES:
        tokens: set[str] = set()
        token_pages: dict[str, list[int]] = {}
        pattern = re.compile(rf"\b{re.escape(prefix)}\d+[a-z]?\b", re.IGNORECASE)
        for printed_page in range(first_printed, last_printed + 1):
            # The report has eight front-matter pages before printed page 1.
            physical_page_index = printed_page + 7
            if physical_page_index >= len(text_pages):
                raise ValueError(f"NASA/TM PDF does not contain printed page {printed_page}")
            page_text = text_pages[physical_page_index]
            for match in pattern.finditer(page_text):
                test_id = match.group(0)
                tokens.add(test_id)
                token_pages.setdefault(test_id.casefold(), []).append(printed_page)
        ids_by_pi[pi] = tokens
        for test_id, pages in token_pages.items():
            pages_by_id[(pi, test_id)] = sorted(set(pages))

    return ids_by_pi, pages_by_id


def build_crosswalk(
    rows: list[dict[str, str]],
    appendix_ids: dict[str, set[str]],
    pages_by_id: dict[tuple[str, str], list[int]],
) -> list[dict[str, Any]]:
    """Return one source-row-to-report status record per PSI CSV row."""
    output: list[dict[str, Any]] = []
    seen: Counter[tuple[str, str]] = Counter()
    for source_line, row in enumerate(rows, start=2):
        pi = row["PI"].strip()
        test_id = row["Test #"].strip()
        key = (pi, test_id.casefold())
        seen[key] += 1
        if pi not in appendix_ids:
            raise ValueError(f"Unknown PI in PSI-25 CSV at line {source_line}: {pi!r}")
        in_report = any(value.casefold() == test_id.casefold() for value in appendix_ids[pi])
        table = next((item[2] for item in PI_TABLES if item[0] == pi), "")
        output.append({
            "csv_line": source_line,
            "principal_investigator": pi,
            "test_id": test_id,
            "appendix_table": table,
            "report_printed_pages": ",".join(map(str, pages_by_id.get(key, []))) if in_report else "",
            "crosswalk_status": "matched_identifier" if in_report else "not_found_in_appendix_a",
            "duplicate_pi_test_key": "true" if seen[key] > 1 else "false",
        })
    return output


def read_source_rows(csv_path: Path = CSV_PATH) -> list[dict[str, str]]:
    with csv_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"PI", "Test #"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"PSI-25 CSV is missing required columns: {sorted(required)}")
        rows = list(reader)
    if any(not row.get("PI", "").strip() or not row.get("Test #", "").strip() for row in rows):
        raise ValueError("A PSI-25 source row has a blank PI or Test #; no row was discarded")
    return rows


def run(csv_path: Path = CSV_PATH, pdf_path: Path = PDF_PATH) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = read_source_rows(csv_path)
    appendix_ids, pages_by_id = extract_appendix_ids(pdf_path)
    crosswalk = build_crosswalk(rows, appendix_ids, pages_by_id)
    duplicate_keys = Counter((r["principal_investigator"], r["test_id"].casefold()) for r in crosswalk)
    summary = {
        "csv_row_count": len(rows),
        "unique_pi_test_keys": len(duplicate_keys),
        "duplicate_pi_test_keys": sum(count > 1 for count in duplicate_keys.values()),
        "appendix_identifier_counts": {pi: len(ids) for pi, ids in appendix_ids.items()},
        "appendix_identifier_total": sum(len(ids) for ids in appendix_ids.values()),
        "matched_identifier_rows": sum(r["crosswalk_status"] == "matched_identifier" for r in crosswalk),
        "not_found_rows": [
            {"csv_line": r["csv_line"], "pi": r["principal_investigator"], "test_id": r["test_id"]}
            for r in crosswalk if r["crosswalk_status"] != "matched_identifier"
        ],
    }
    return crosswalk, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="crosswalk CSV output path (default: data/processed/audit/bass_ii_report_crosswalk.csv)")
    args = parser.parse_args()
    crosswalk, summary = run()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fields = ["csv_line", "principal_investigator", "test_id", "appendix_table",
              "report_printed_pages", "crosswalk_status", "duplicate_pi_test_key"]
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(crosswalk)
    print(f"crosswalk_csv={args.output.relative_to(ROOT) if args.output.is_relative_to(ROOT) else args.output}")
    for key, value in summary.items():
        print(f"{key}={value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
