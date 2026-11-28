
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"


def load_report(filename):
    with open(REPORTS / filename, "r") as f:
        return json.load(f)


def main():
    rf = load_report("autoencoder_report.json")
    acoustic = load_report("acoustic_autoencoder_report.json")

    results = {}

    for name, rf_key, audio_key in [
        ("normal", "normal_rf", "normal_audio"),
        ("suspicious", "suspicious_rf", "suspicious_audio")
    ]:
        rf_status = rf[rf_key]["status"]
        audio_status = acoustic[audio_key]["status"]

        overall = (
            "SUSPICIOUS"
            if rf_status == "SUSPICIOUS" or audio_status == "SUSPICIOUS"
            else "NORMAL"
        )

        results[name] = {
            "rf_status": rf_status,
            "acoustic_status": audio_status,
            "overall_status": overall
        }

    output = REPORTS / "ai_combined_report.json"

    with open(output, "w") as f:
        json.dump(results, f, indent=4)

    print(json.dumps(results, indent=4))
    print(f"\nCombined AI report saved: {output}")


if __name__ == "__main__":
    main()
