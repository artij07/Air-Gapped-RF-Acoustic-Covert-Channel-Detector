import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

PIPELINE_STAGES = [
    ("RF Anomaly Detection", "rf_anomaly_detector.py"),
    ("Acoustic Anomaly Detection", "acoustic_anomaly_detector.py"),
    ("Combined Monitoring", "combined_monitor.py")
]


def main():
    print("\nAETHERHOUND - UNIFIED DETECTION PIPELINE")
    print("=" * 50)

    for stage_name, script_name in PIPELINE_STAGES:
        script_path = ROOT / "simulation" / script_name

        print(f"\n[RUNNING] {stage_name}", flush=True)

        try:
            subprocess.run(
                [sys.executable, str(script_path)],
                cwd=ROOT,
                check=True
            )
        except subprocess.CalledProcessError as error:
            print(f"\n[FAILED] {stage_name}")
            print(f"Exit code: {error.returncode}")
            raise SystemExit(error.returncode)

    print("\n" + "=" * 50)
    print("[SUCCESS] All detection stages completed.")
    print("[INFO] RF, acoustic and combined reports generated.")


if __name__ == "__main__":
    main()