import unittest

from scripts.reconcile_bass_ii import CSV_PATH, PDF_PATH, build_crosswalk, run
from scripts.extract_bass_ii_appendix import (
    APPENDIX_GAS_COLUMNS,
    build_extraction,
    extract_appendix_observations,
    extract_observations_from_lines,
    read_source_rows,
)
from scripts.code_bass_ii_observations import code_observation
from scripts.build_bass_ii_review_queue import build_review_queue
from scripts.audit_bass_ii_coverage import build_coverage_rows


class BassIIReconciliationTests(unittest.TestCase):
    def test_appendix_observation_text_keeps_wrapped_lines_and_stops_at_next_id(self):
        observation_column = 190
        row_a = "date  test-id A1".ljust(observation_column) + "Flame spread, then extinguished"
        continuation = "".ljust(observation_column) + "after flow was reduced"
        row_b = "date  test-id A2".ljust(observation_column) + "No sustained flame"

        result = extract_observations_from_lines(
            [(103, row_a), (103, continuation), (104, row_b)],
            {"A1", "A2"},
        )

        self.assertEqual(result["a1"]["appendix_observation_raw"],
                         "Flame spread, then extinguished\nafter flow was reduced")
        self.assertEqual(result["a1"]["observation_pages"], "103")
        self.assertEqual(result["a2"]["appendix_observation_raw"], "No sustained flame")

    def test_repeated_table_header_is_separated_from_observation_and_retained_as_artifact(self):
        observation_column = 190
        row_a = "date  test-id A1".ljust(observation_column) + "Flame spread then ended"
        header = "".ljust(observation_column) + "Test observations and anomalies (ignited, spread, extinguished)"
        footnote = "".ljust(observation_column) + "Greenwich Mean Time"
        row_b = "date  test-id A2".ljust(observation_column) + "No sustained flame"

        result = extract_observations_from_lines(
            [(103, row_a), (104, header), (104, footnote), (104, row_b)],
            {"A1", "A2"},
        )

        self.assertEqual(result["a1"]["appendix_observation_raw"], "Flame spread then ended")
        self.assertEqual(result["a1"]["appendix_layout_artifact_raw"],
                         "Test observations and anomalies (ignited, spread, extinguished)\nGreenwich Mean Time")
        self.assertEqual(result["a1"]["layout_artifact_pages"], "104")

    def test_conservative_phrase_coder_handles_pilot_cases(self):
        cases = [
            ("Ignited very quickly, turned flow off after spread halfway; flame extinguished very quickly",
             "ignition_established_reported", "spread_reported", "partial_sample_reported",
             "operator_intervention_reported|extinction_reported_unspecified"),
            ("Ignited briefly but did not spread at all and extinguished while the igniter was still on",
             "brief_or_unsustained_ignition_reported", "no_spread_reported", "not_applicable",
             "extinction_reported_unspecified"),
            ("Tried to ignite, flame would not sustain", "ambiguous", "not_reported", "not_reported", "not_reported"),
            ("Spread at 10 cm/s, did not blowoff", "ignition_established_reported", "spread_reported", "extent_unspecified", "not_reported"),
            ("Test to get limiting spread rate", "not_reported", "not_reported", "not_reported", "not_reported"),
            ("Very low velocity to get limiting spread rate; pot 0.32 spread, 0.31 spread",
             "ignition_established_reported", "spread_reported", "extent_unspecified", "not_reported"),
            ("Did not ignite with moved igniter", "explicit_no_ignition_reported", "not_reported", "not_applicable", "not_reported"),
            ("Blowoff fan 97", "ignition_established_reported", "not_reported", "not_reported", "blowoff_reported"),
            ("25-min burn; turned down flow to extinguish", "ignition_established_reported",
             "not_reported", "not_reported", "operator_intervention_reported|extinction_reported_unspecified"),
            ("Flame extinguished as soon as flow was turned down", "ignition_established_reported",
             "not_reported", "not_reported", "operator_intervention_reported|extinction_reported_unspecified"),
            ("Stable burns at slightly higher flows; leading edge blowoff", "ignition_established_reported",
             "not_reported", "not_reported", "blowoff_reported"),
            ("Burned with decreasing flows until it went out on its own at 5 cm/s",
             "ignition_established_reported", "not_reported", "not_reported", "self_extinction_reported"),
            ("Ignition at 5 cm/s then fan pot turned down slowly; spreads halfway; flame goes out",
             "ignition_established_reported", "spread_reported", "partial_sample_reported",
             "operator_intervention_reported|extinction_reported_unspecified"),
            ("Brief ignition but flame extinguished before spreading beyond igniter",
             "brief_or_unsustained_ignition_reported", "limited_to_igniter_region_reported",
             "not_beyond_igniter_reported", "extinction_reported_unspecified"),
            ("Tried to blowoff, but did not", "not_reported", "not_reported", "not_reported", "not_reported"),
            ("Hard to ignite, broke two igniters, burned for 9 min then blew off",
             "ignition_established_reported", "not_reported", "not_reported", "blowoff_reported"),
            ("Tried to ignite flattened end of sample; igniter broke after third attempt",
             "ambiguous", "not_reported", "not_reported", "not_reported"),
            ("Multiple ignition attempts, brief flames go out",
             "brief_or_unsustained_ignition_reported", "not_reported", "not_reported", "extinction_reported_unspecified"),
        ]
        for text, ignition, spread, extent, termination in cases:
            with self.subTest(text=text):
                result = code_observation(text)
                self.assertEqual(result["ignition_result"], ignition)
                self.assertEqual(result["spread_evidence"], spread)
                self.assertEqual(result["spread_extent"], extent)
                self.assertEqual(result["termination_event"], termination)
        self.assertEqual(code_observation("Tried to blowoff, but did not")["blowoff_evidence"],
                         "blowoff_explicitly_not_reported")

    def test_review_queue_prioritizes_unmatched_ambiguous_and_artifact_rows(self):
        extraction = [
            {"pi": "Olson", "test_id": "O20", "psi_csv_line": "72", "report_printed_page": "",
             "appendix_row_status": "not_found_in_appendix_a", "text_extraction_review_status": "not_present_in_appendix_a",
             "appendix_layout_artifact_raw": "", "layout_artifact_status": "not_present_in_appendix_a",
             "appendix_observation_raw": ""},
            {"pi": "Ferkul", "test_id": "F2", "psi_csv_line": "40", "report_printed_page": "105",
             "appendix_row_status": "matched_text_layer", "text_extraction_review_status": "unreviewed_pypdf_layout_text",
             "appendix_layout_artifact_raw": "", "layout_artifact_status": "none_detected",
             "appendix_observation_raw": "Tried to ignite, flame would not sustain"},
        ]
        coding = [
            {"pi": "Olson", "test_id": "O20", "coding_status": "not_in_appendix_a_uncoded",
             "ignition_result": "not_reported", "spread_evidence": "not_reported", "spread_extent": "not_reported",
             "blowoff_evidence": "not_reported", "termination_event": "not_reported"},
            {"pi": "Ferkul", "test_id": "F2", "coding_status": "provisional_ai_rule_based_unverified",
             "ignition_result": "ambiguous", "spread_evidence": "not_reported", "spread_extent": "not_reported",
             "blowoff_evidence": "not_reported", "termination_event": "not_reported"},
        ]
        result = build_review_queue(extraction, coding)

        self.assertEqual([row["test_id"] for row in result], ["O20", "F2"])
        self.assertEqual([row["review_priority"] for row in result], ["critical", "high"])
        self.assertTrue(all(row["manual_review_status"] == "pending_for_all_rows" for row in result))

    def test_coverage_audit_separates_blank_cells_from_dash_placeholders(self):
        source = [
            {"PI": "Miller", "Test #": "M1", "Fan display": "10"},
            {"PI": "Miller", "Test #": "M2", "Fan display": ""},
        ]
        appendix = [
            {"pi": "Miller", "test_id": "M1", "appendix_row_status": "matched_text_layer",
             "appendix_observation_raw": "-----", "appendix_gas_parse_status": "eight_tokens_unreviewed",
             "appendix_layout_artifact_raw": ""},
            {"pi": "Miller", "test_id": "M2", "appendix_row_status": "matched_text_layer",
             "appendix_observation_raw": "steady flame", "appendix_gas_parse_status": "unparsed_text_layout",
             "appendix_layout_artifact_raw": "header"},
        ]
        result = build_coverage_rows(source, appendix)
        by_field = {(r["pi"], r["field_or_metric"]): r for r in result}

        fan = by_field[("Miller", "PSI CSV: Fan display")]
        self.assertEqual((fan["nonblank_or_count"], fan["blank_or_not_applicable"]), ("1", "1"))
        dash = by_field[("Miller", "Appendix A: dash-only observation cells")]
        self.assertEqual(dash["nonblank_or_count"], "1")
        note = by_field[("Miller", "Appendix A: non-dash observation text")]
        self.assertEqual(note["nonblank_or_count"], "1")

    def test_appendix_gas_values_are_retained_as_raw_tokens(self):
        row = ("date  test-id A1  frames 62".ljust(130)
               + "22.2 21.7 20.6 20.1 0.44 0.85 -1 51  Flame spread, then extinguished")
        result = extract_observations_from_lines([(110, row)], {"A1"})

        self.assertEqual(result["a1"]["appendix_gas_raw_tokens"],
                         ["22.2", "21.7", "20.6", "20.1", "0.44", "0.85", "-1", "51"])

    @unittest.skipUnless(CSV_PATH.is_file() and PDF_PATH.is_file(),
                         "local PSI-25 source files are not included in this checkout")
    def test_actual_appendix_extraction_keeps_selected_raw_rows_and_pages(self):
        extracted = build_extraction(read_source_rows(), extract_appendix_observations())
        by_key = {(row["pi"], row["test_id"]): row for row in extracted}
        expected = {
            ("Miller", "M5"): ("109", ["22.2", "19.0", "20.6", "17.4", "0.44", "3.22", "9", ">500"]),
            ("Olson", "O6"): ("111", ["16.7", "16.0", "15.8", "15.1", "0.32", "0.74", "1", "232"]),
            ("Fernandez-Pello", "P3b"): ("107", ["17.4", "16.8", "16.3", "15.7", "0.51", "failed", "33", "79"]),
        }
        for key, (page, gas_values) in expected.items():
            with self.subTest(test=key):
                row = by_key[key]
                self.assertEqual(row["report_printed_page"], page)
                self.assertEqual(row["appendix_gas_parse_status"], "eight_tokens_unreviewed")
                self.assertEqual([row[name] for name in APPENDIX_GAS_COLUMNS], gas_values)
                self.assertEqual(row["text_extraction_review_status"], "unreviewed_pypdf_layout_text")
        self.assertEqual(by_key[("Olson", "O20")]["appendix_row_status"], "not_found_in_appendix_a")
        for key in [("Bhattacharjee", "B17"), ("Olson", "O2"),
                    ("Fernandez-Pello", "P21b"), ("T'ien", "T24"), ("Miller", "M18")]:
            with self.subTest(header_artifact=key):
                self.assertNotIn("Test observations and anomalies", by_key[key]["appendix_observation_raw"])
                self.assertIn("observations and anomalies", by_key[key]["appendix_layout_artifact_raw"])

    @unittest.skipUnless(CSV_PATH.is_file() and PDF_PATH.is_file(),
                         "local PSI-25 source files are not included in this checkout")
    def test_collected_psi_table_matches_126_appendix_identifiers_and_keeps_three_extras(self):
        crosswalk, summary = run()

        self.assertEqual(summary["csv_row_count"], 129)
        self.assertEqual(summary["unique_pi_test_keys"], 129)
        self.assertEqual(summary["duplicate_pi_test_keys"], 0)
        self.assertEqual(summary["appendix_identifier_total"], 126)
        self.assertEqual(summary["matched_identifier_rows"], 126)
        self.assertEqual(summary["not_found_rows"], [
            {"csv_line": 72, "pi": "Olson", "test_id": "O20"},
            {"csv_line": 73, "pi": "Olson", "test_id": "O21"},
            {"csv_line": 74, "pi": "Olson", "test_id": "O22"},
        ])
        self.assertEqual(len(crosswalk), 129)

    def test_crosswalk_preserves_matched_and_unmatched_source_rows(self):
        rows = [
            {"PI": "Bhattacharjee", "Test #": "B1"},
            {"PI": "Olson", "Test #": "O20"},
        ]
        appendix_ids = {"Bhattacharjee": {"B1"}, "Olson": {"O2"}}
        pages = {("Bhattacharjee", "b1"): [103]}

        result = build_crosswalk(rows, appendix_ids, pages)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["csv_line"], 2)
        self.assertEqual(result[0]["crosswalk_status"], "matched_identifier")
        self.assertEqual(result[0]["report_printed_pages"], "103")
        self.assertEqual(result[1]["csv_line"], 3)
        self.assertEqual(result[1]["crosswalk_status"], "not_found_in_appendix_a")
        self.assertEqual(result[1]["report_printed_pages"], "")
        self.assertEqual(result[1]["duplicate_pi_test_key"], "false")

    def test_duplicate_pi_test_keys_are_flagged_without_dropping_rows(self):
        rows = [
            {"PI": "Miller", "Test #": "M1"},
            {"PI": "Miller", "Test #": "m1"},
        ]
        result = build_crosswalk(rows, {"Miller": {"M1"}}, {("Miller", "m1"): [108]})

        self.assertEqual(len(result), 2)
        self.assertEqual([row["duplicate_pi_test_key"] for row in result], ["false", "true"])

    def test_unknown_pi_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "Unknown PI"):
            build_crosswalk([{"PI": "Unknown", "Test #": "X1"}], {}, {})


if __name__ == "__main__":
    unittest.main()
