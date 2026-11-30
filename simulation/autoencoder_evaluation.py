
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

    results = {
        "RF Autoencoder": {
            "normal_status": rf["normal_rf"]["status"],
            "suspicious_status": rf["suspicious_rf"]["status"],
            "normal_error": rf["normal_rf"]["mean_error"],
            "suspicious_error": rf["suspicious_rf"]["mean_error"]
        },
        "Acoustic Autoencoder": {
            "normal_status": acoustic["normal_audio"]["status"],
            "suspicious_status": acoustic["suspicious_audio"]["status"],
            "normal_error": acoustic["normal_audio"]["mean_error"],
            "suspicious_error": acoustic["suspicious_audio"]["mean_error"]
        }
    }

    for name, data in results.items():
        data["classification_check"] = (
            "PASS"
            if data["normal_status"] == "NORMAL"
            and data["suspicious_status"] == "SUSPICIOUS"
            else "CHECK"
        )

    output = REPORTS / "autoencoder_evaluation_report.json"

    with open(output, "w") as f:
        json.dump(results, f, indent=4)

    print(json.dumps(results, indent=4))
    print(f"\nEvaluation report saved: {output}")


if __name__ == "__main__":
    main()
