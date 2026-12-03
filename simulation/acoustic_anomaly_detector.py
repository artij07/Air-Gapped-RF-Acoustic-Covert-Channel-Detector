import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import spectrogram


ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "dataset" / "acoustic"
REPORT_DIR = ROOT / "reports"


class AcousticAnomalyDetector:

    def __init__(
        self,
        target_low=950,
        target_high=1050,
        energy_threshold=0.0005,
        pulse_threshold=2
    ):
        self.target_low = target_low
        self.target_high = target_high
        self.energy_threshold = energy_threshold
        self.pulse_threshold = pulse_threshold

    def analyze(self, filename):

        file_path = AUDIO_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"Audio dataset not found: {file_path}"
            )

        audio, sample_rate = sf.read(file_path)

        if audio.size == 0:
            raise ValueError("Audio file is empty")

        if audio.ndim > 1:
            audio = np.mean(audio, axis=1)

        if audio.ndim != 1 or len(audio) < 16:
            raise ValueError("Audio must contain at least 16 samples")

        if not np.all(np.isfinite(audio)):
            raise ValueError("Audio contains invalid values")

        if sample_rate <= 0:
            raise ValueError("Invalid audio sample rate")

        if sample_rate / 2 < self.target_high:
            raise ValueError(
                "Sample rate is too low for the target frequency band"
            )

        nperseg = min(1024, len(audio))
        nfft = max(1024, 2 ** int(np.ceil(np.log2(nperseg))))

        frequencies, times, power = spectrogram(
            audio,
            fs=sample_rate,
            window="hann",
            nperseg=nperseg,
            noverlap=nperseg // 2,
            nfft=nfft
        )

        target_band = (
            (frequencies >= self.target_low) &
            (frequencies <= self.target_high)
        )

        if not np.any(target_band):
            raise ValueError("No frequency bins found in target band")

        target_power = power[target_band, :]
        window_energy = np.sum(target_power, axis=0)

        baseline = float(np.median(window_energy))
        maximum = float(np.max(window_energy))

        threshold = max(
            baseline * 3,
            self.energy_threshold
        )

        active_windows = window_energy > threshold

        pulse_count = int(
            active_windows[0]
            + np.sum(
                active_windows[1:] &
                ~active_windows[:-1]
            )
        )

        suspicious = (
            pulse_count >= self.pulse_threshold
            and maximum > self.energy_threshold
        )

        return {
            "status": "SUSPICIOUS" if suspicious else "NORMAL",
            "pulse_count": pulse_count,
            "target_frequency_band_hz": [
                self.target_low,
                self.target_high
            ],
            "active_windows": int(np.sum(active_windows)),
            "mean_target_energy": round(
                float(np.mean(window_energy)), 8
            ),
            "peak_target_energy": round(maximum, 8),
            "detection_threshold": round(float(threshold), 8),
            "sample_rate": int(sample_rate)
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

    print(f"\nAcoustic report saved: {report_path}")


if __name__ == "__main__":
    main()