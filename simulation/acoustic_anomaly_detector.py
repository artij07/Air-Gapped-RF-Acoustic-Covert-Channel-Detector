
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import spectrogram, find_peaks


ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "dataset" / "acoustic"
REPORT_DIR = ROOT / "reports"


class AcousticAnomalyDetector:

    def analyze(self, filename):

        audio, sample_rate = sf.read(AUDIO_DIR / filename)

        if audio.ndim > 1:
            audio = np.mean(audio, axis=1)

        frequencies, times, power = spectrogram(
            audio,
            fs=sample_rate,
            window="hann",
            nperseg=1024,
            noverlap=512
        )

        # Artificial target frequency band
        target_band = (
            (frequencies >= 950) &
            (frequencies <= 1050)
        )

        target_power = power[target_band, :]

        # Calculate energy per time window
        window_energy = np.sum(target_power, axis=0)

        # Adaptive threshold based on signal energy
        baseline = np.median(window_energy)
        maximum = np.max(window_energy)

        threshold = max(
            baseline * 3,
            0.0005
        )

        active_windows = window_energy > threshold

        # Count rising edges
        pulse_count = int(
            np.sum(
                active_windows[1:] &
                ~active_windows[:-1]
            )
        )

        # Measure target-band energy
        mean_energy = float(np.mean(window_energy))
        peak_energy = float(maximum)

        # Detection decision
        suspicious = (
            pulse_count >= 2 and
            peak_energy > 0.0005
        )

        return {
            "status": "SUSPICIOUS" if suspicious else "NORMAL",
            "pulse_count": pulse_count,
            "target_frequency_hz": 1000,
            "active_windows": int(np.sum(active_windows)),
            "mean_target_energy": round(mean_energy, 8),
            "peak_target_energy": round(peak_energy, 8),
            "detection_threshold": round(float(threshold), 8)
        }


def main():

    detector = AcousticAnomalyDetector()

    results = {}

    print("\nAETHERHOUND - ACOUSTIC ANOMALY DETECTION")
    print("=" * 45)

    for filename in [
        "normal_audio.wav",
        "suspicious_audio.wav"
    ]:

        result = detector.analyze(filename)
        results[filename] = result

        print(f"\nFile: {filename}")
        print(f"Status: {result['status']}")
        print(f"Pulse Count: {result['pulse_count']}")
        print(f"Active Windows: {result['active_windows']}")
        print(f"Peak Energy: {result['peak_target_energy']}")

    REPORT_DIR.mkdir(exist_ok=True)

    report_path = REPORT_DIR / "acoustic_detection_report.json"

    with open(report_path, "w") as file:
        json.dump(results, file, indent=4)

    print("\n" + "=" * 45)
    print(f"Acoustic report saved: {report_path}")


if __name__ == "__main__":
    main()
