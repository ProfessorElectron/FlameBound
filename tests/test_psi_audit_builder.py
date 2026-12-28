import unittest

from scripts.build_psi_audit import is_bass_matrix_candidate


class BassMatrixCandidateTests(unittest.TestCase):
    def test_complete_composite_key_is_candidate(self):
        self.assertTrue(is_bass_matrix_candidate("as run matrix", 1, 1, 4))
        self.assertTrue(is_bass_matrix_candidate("as run matrix", 24, "12-R2", 27))

    def test_partial_identifier_note_is_not_candidate(self):
        self.assertFalse(is_bass_matrix_candidate("as run matrix", "STOW", None, None))
        self.assertFalse(is_bass_matrix_candidate("as run matrix", "camera note", "", ""))

    def test_setup_and_no_data_labels_are_not_candidates(self):
        self.assertFalse(is_bass_matrix_candidate("as run matrix", 1, "SETUP", 4))
        self.assertFalse(is_bass_matrix_candidate("as run matrix", "No data for run", 5, 4))

    def test_availability_sheets_are_never_test_candidates(self):
        self.assertFalse(is_bass_matrix_candidate("Data without TP", 1, 2, 3))
        self.assertFalse(is_bass_matrix_candidate("TP without Data", 1, 2, 3))


if __name__ == "__main__":
    unittest.main()
