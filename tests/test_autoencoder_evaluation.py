
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "reports" / "autoencoder_evaluation_report.json"


class TestAutoencoderEvaluation(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with open(REPORT, "r") as file:
            cls.results = json.load(file)

    def test_rf_classification(self):
        rf = self.results["RF Autoencoder"]
        self.assertEqual(rf["normal_status"], "NORMAL")
        self.assertEqual(rf["suspicious_status"], "SUSPICIOUS")
        self.assertEqual(rf["classification_check"], "PASS")

    def test_acoustic_classification(self):
        acoustic = self.results["Acoustic Autoencoder"]
        self.assertEqual(acoustic["normal_status"], "NORMAL")
        self.assertEqual(acoustic["suspicious_status"], "SUSPICIOUS")
        self.assertEqual(acoustic["classification_check"], "PASS")

    def test_suspicious_error_is_higher(self):
        for model in self.results.values():
            self.assertGreater(
                model["suspicious_error"],
                model["normal_error"]
            )


if __name__ == "__main__":
    unittest.main()
