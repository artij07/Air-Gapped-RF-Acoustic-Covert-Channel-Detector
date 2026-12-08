
import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent.parent
INTERVAL = 5

PIPELINE_STAGES = [
    ("RF Anomaly Detection", "rf_anomaly_detector.py"),
    ("Acoustic Anomaly Detection", "acoustic_anomaly_detector.py"),
    ("Combined Monitoring", "combined_monitor.py")
]


def run_pipeline():
    print("\n" + "=" * 55, flush=True)
    print("AETHERHOUND - CONTINUOUS DETECTION MONITOR", flush=True)
    print("Cycle started:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 55, flush=True)

    for stage_name, script_name in PIPELINE_STAGES:
        script_path = ROOT / "simulation" / script_name

        print(f"\n[RUNNING] {stage_name}", flush=True)

        try:
            subprocess.run(
                [sys.executable, str(script_path)],
                cwd=ROOT,
                check=True,
                timeout=60
            )

            print(f"[SUCCESS] {stage_name}", flush=True)

        except subprocess.TimeoutExpired:
            print(f"[TIMEOUT] {stage_name}", flush=True)
            return False

        except subprocess.CalledProcessError as error:
            print(f"[FAILED] {stage_name}: {error.returncode}", flush=True)
            return False

    print("\n[SUCCESS] Detection cycle completed.", flush=True)
    return True


def main():
    print("\nAETHERHOUND CONTINUOUS MONITORING STARTED")
    print("Detection interval:", INTERVAL, "seconds")
    print("Press Ctrl+C to stop monitoring.")

    cycle = 0

    try:
        while True:
            cycle += 1

            print(f"\n\n[CYCLE {cycle}]")
            run_pipeline()

            print(
                f"\n[WAITING] Next detection cycle in {INTERVAL} seconds...",
                flush=True
            )

            time.sleep(INTERVAL)

    except KeyboardInterrupt:
        print("\n[STOPPED] Continuous monitoring stopped by user.")


if __name__ == "__main__":
    main()
