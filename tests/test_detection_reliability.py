import unittest
from unittest.mock import patch

import numpy as np

from simulation.rf_anomaly_detector import RFAnomalyDetector
from simulation.acoustic_anomaly_detector import AcousticAnomalyDetector


class TestRFDetectionReliability(unittest.TestCase):

    def setUp(self):
        self.detector = RFAnomalyDetector()

    def test_empty_signal_rejected(self):
        with self.assertRaises(ValueError):
            self.detector.analyze(np.array([]))

    def test_invalid_signal_rejected(self):
        with self.assertRaises(ValueError):
            self.detector.analyze(np.array([1.0, np.nan, 2.0]))

    def test_normal_signal_classified(self):
        time = np.arange(5000) / 1000
        signal = np.sin(2 * np.pi * 50 * time)
        result = self.detector.analyze(signal)
        self.assertEqual(result["status"], "NORMAL")

    def test_suspicious_signal_detected(self):
        time = np.arange(5000) / 1000
        signal = (
            0.5 * np.sin(2 * np.pi * 50 * time)
            + 1.5 * np.sin(2 * np.pi * 250 * time)
        )
        result = self.detector.analyze(signal)
        self.assertEqual(result["status"], "SUSPICIOUS")


class TestAcousticDetectionReliability(unittest.TestCase):

    def setUp(self):
        self.detector = AcousticAnomalyDetector()

    @patch("simulation.acoustic_anomaly_detector.Path.exists", return_value=True)
    @patch("simulation.acoustic_anomaly_detector.sf.read",
           return_value=(np.array([]), 16000))
    def test_empty_audio_rejected(self, mock_read, mock_exists):
        with self.assertRaises(ValueError):
            self.detector.analyze("test.wav")

    @patch("simulation.acoustic_anomaly_detector.Path.exists", return_value=True)
    @patch("simulation.acoustic_anomaly_detector.sf.read",
           return_value=(np.array([0.1, np.nan, 0.2] * 100), 16000))
    def test_invalid_audio_rejected(self, mock_read, mock_exists):
        with self.assertRaises(ValueError):
            self.detector.analyze("test.wav")


if __name__ == "__main__":
    unittest.main()