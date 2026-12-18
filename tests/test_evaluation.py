import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from metrics.jaccard_similarity import score


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.reference = pd.DataFrame({"row_id": [1, 2], "result": ["10", "20,30"], "Usage": ["Public", "Private"]})
        self.correct = self.reference[["row_id", "result"]].copy()

    def test_row_order_does_not_change_the_score(self):
        original = self.correct.copy(deep=True)
        self.assertEqual(score(self.reference, self.correct.iloc[::-1], "row_id"), 100)
        pd.testing.assert_frame_equal(self.correct, original)

    def test_real_jaccard_uses_sets_and_averages_questions(self):
        self.correct["result"] = ["10,10,99", "20"]
        self.assertEqual(score(self.reference, self.correct, "row_id"), 50)

    def test_wrong_question_ids_are_rejected(self):
        self.correct["row_id"] = [99, 98]
        with self.assertRaises(ValueError):
            score(self.reference, self.correct, "row_id")

    def test_missing_extra_and_duplicate_rows_are_rejected(self):
        variants = [self.correct.iloc[:1], pd.concat([self.correct, self.correct.iloc[:1]]),
                    pd.concat([self.correct, pd.DataFrame({"row_id": [3], "result": ["10"]})])]
        for variant in variants:
            with self.subTest(rows=len(variant)), self.assertRaises(ValueError):
                score(self.reference, variant, "row_id")

    def test_invalid_schema_and_results_are_rejected(self):
        variants = [self.correct.drop(columns="result"), self.correct.assign(extra="x"),
                    self.correct.assign(row_id=[None, 2]), self.correct.assign(result=["10,x", "20"]),
                    self.correct.assign(result=[1.5, 20])]
        for variant in variants:
            with self.subTest(), self.assertRaises(ValueError):
                score(self.reference, variant, "row_id")

    def test_abstention_does_not_reward_a_missing_answer(self):
        self.correct["result"] = ["", "20,30"]
        self.assertEqual(score(self.reference, self.correct, "row_id"), 50)

    def test_cli_default_reference_works_outside_project_directory(self):
        # La ground truth viene usata soltanto per verificare il calcolatore,
        # senza coinvolgere generazione, agenti o provider esterni.
        with tempfile.TemporaryDirectory() as directory:
            reference = pd.read_csv(ROOT / "Dataset/ground_truth/ground_truth_mapped.csv", dtype=str)
            submission = Path(directory) / "answers.csv"
            reference[["row_id", "result"]].iloc[::-1].to_csv(submission, index=False)
            run = subprocess.run([sys.executable, str(ROOT / "src/evaluation.py"), "--submission", str(submission)],
                                 cwd=directory, text=True, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("100.0000", run.stdout)


if __name__ == "__main__":
    unittest.main()
