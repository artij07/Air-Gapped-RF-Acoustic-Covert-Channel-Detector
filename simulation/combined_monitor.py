
import json
import logging
from pathlib import Path
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from event_logger import get_logger, log_event

ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT / "reports"

console = Console()
logger = get_logger("AetherHound")


def load_report(filename):
    path = REPORT_DIR / filename

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def main():
    rf_results = load_report("rf_detection_report.json")
    acoustic_results = load_report("acoustic_detection_report.json")

    rf_status = rf_results["suspicious_rf.csv"]["status"]
    acoustic_status = acoustic_results["suspicious_audio.wav"]["status"]

    overall_status = (
        "THREAT DETECTED"
        if rf_status == "SUSPICIOUS"
        or acoustic_status == "SUSPICIOUS"
        else "NORMAL"
    )

    # Record RF detection event
    log_event(
        logger,
        "RF detection completed",
        subsystem="RF",
        status=rf_status,
        severity=logging.WARNING if rf_status == "SUSPICIOUS" else logging.INFO
    )

    # Record acoustic detection event
    log_event(
        logger,
        "Acoustic detection completed",
        subsystem="ACOUSTIC",
        status=acoustic_status,
        severity=logging.WARNING if acoustic_status == "SUSPICIOUS" else logging.INFO
    )

    # Record combined system status
    log_event(
        logger,
        "Combined threat analysis completed",
        subsystem="SYSTEM",
        status=overall_status,
        severity=logging.WARNING if overall_status == "THREAT DETECTED" else logging.INFO
    )

    table = Table(title="AETHERHOUND SENSOR MONITOR")
    table.add_column("Sensor", style="cyan")
    table.add_column("Detection Status", style="white")

    table.add_row("Virtual SDR / RF", rf_status)
    table.add_row("Virtual Microphone", acoustic_status)

    console.print(
        Panel(
            f"[bold red]{overall_status}[/bold red]"
            if overall_status == "THREAT DETECTED"
            else f"[bold green]{overall_status}[/bold green]",
            title="SYSTEM STATUS"
        )
    )

    console.print(table)

    combined_report = {
        "timestamp": datetime.now().isoformat(),
        "rf_status": rf_status,
        "acoustic_status": acoustic_status,
        "overall_status": overall_status
    }

    output_path = REPORT_DIR / "combined_detection_report.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(combined_report, file, indent=4)

    console.print(
        f"\n[green]Combined report saved: {output_path}[/green]"
    )
    console.print("[green]Detection events recorded in logs/detection.log[/green]")


if __name__ == "__main__":
    main()
