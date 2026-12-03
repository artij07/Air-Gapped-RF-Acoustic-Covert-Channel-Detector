import csv
import json
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks


ROOT = Path(__file__).resolve().parent.parent
RF_DIR = ROOT / "dataset" / "rf"
REPORT_DIR = ROOT / "reports"


class RFAnomalyDetector:

    def __init__(
        self,
        sample_rate=1000,
        target_frequency=250,
        frequency_tolerance=2,
        amplitude_threshold=0.5
    ):
        self.sample_rate = sample_rate
        self.target_frequency = target_frequency
        self.frequency_tolerance = frequency_tolerance
        self.amplitude_threshold = amplitude_threshold

    def load_signal(self, filename):
        file_path = RF_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"RF dataset not found: {file_path}"
            )

        with open(file_path, newline="") as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames or "sample" not in reader.fieldnames:
                raise ValueError("CSV must contain a sample column")

            signal = np.array(
                [float(row["sample"]) for row in reader],
                dtype=float
            )

        if len(signal) < 2:
            raise ValueError("RF signal must contain at least 2 samples")

        if not np.all(np.isfinite(signal)):
            raise ValueError("RF signal contains invalid values")

        return signal

    def analyze(self, signal):
        signal = np.asarray(signal, dtype=float)

        if signal.ndim != 1 or len(signal) < 2:
            raise ValueError("Signal must be a 1D array with at least 2 samples")

        if not np.all(np.isfinite(signal)):
            raise ValueError("Signal contains invalid values")

        if self.sample_rate <= 0:
            raise ValueError("Sample rate must be positive")

        signal = signal - np.mean(signal)

        if np.allclose(signal, 0):
            return {
                "status": "NORMAL",
                "suspicious_frequency_detected": False,
                "detected_peaks": []
            }

        window = np.hanning(len(signal))
        fft_values = np.abs(np.fft.rfft(signal * window))

        frequencies = np.fft.rfftfreq(
            len(signal),
            1 / self.sample_rate
        )

        scale = np.sum(window) / 2

        if scale > 0:
            fft_values = fft_values / scale

        peaks, _ = find_peaks(
            fft_values,
            height=0.1
        )

        detected_peaks = []

        for peak in peaks:
            detected_peaks.append({
                "frequency_hz": round(float(frequencies[peak]), 2),
                "amplitude": round(float(fft_values[peak]), 3)
            })

        suspicious_spike = any(
            abs(item["frequency_hz"] - self.target_frequency)
            <= self.frequency_tolerance
            and item["amplitude"] > self.amplitude_threshold
            for item in detected_peaks
        )

        return {
            "status": "SUSPICIOUS" if suspicious_spike else "NORMAL",
            "suspicious_frequency_detected": suspicious_spike,
            "detected_peaks": detected_peaks
        }


if __name__ == "__main__":
    detector = RFAnomalyDetector()
    results = {}

    for filename in ["normal_rf.csv", "suspicious_rf.csv"]:
        signal = detector.load_signal(filename)
        result = detector.analyze(signal)

        results[filename] = result

        print(f"\nFile: {filename}")
        print(f"Status: {result['status']}")
        print(f"Detected Peaks: {result['detected_peaks']}")

    REPORT_DIR.mkdir(exist_ok=True)

    report_path = REPORT_DIR / "rf_detection_report.json"

    with open(report_path, "w") as file:
        json.dump(results, file, indent=4)

    print(f"\n[+] Detection report saved: {report_path}")