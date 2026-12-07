# AETHERHOUND
## Air-Gapped RF & Acoustic Covert Channel Detector

AETHERHOUND is a software-based cybersecurity project designed to simulate the detection of suspicious communication patterns in air-gapped environments using Radio Frequency (RF) and acoustic signal analysis.

The project combines digital signal processing, anomaly detection, autoencoder-based experimental analysis, automated testing, and a Streamlit-based Security Operations Center (SOC) dashboard.

> **Project scope:** This version uses synthetic RF and acoustic datasets for software simulation. Physical SDR, Raspberry Pi, and microphone integration and real-world hardware validation are outside the scope of this implementation.

## 1. Project Objectives

- Simulate normal and suspicious RF signal patterns.
- Analyze acoustic signals for suspicious frequency-band activity.
- Apply signal-processing techniques for anomaly identification.
- Experiment with autoencoder-based anomaly detection.
- Combine RF and acoustic detection results.
- Generate detection reports and structured event logs.
- Display monitoring results through an interactive SOC dashboard.

## 2. System Architecture

AETHERHOUND follows a modular architecture:

1. **Synthetic Dataset Layer:** Provides normal and suspicious RF and acoustic samples.
2. **Signal Processing Layer:** Performs FFT-based RF analysis and acoustic spectrogram analysis.
3. **Detection Layer:** Identifies suspicious RF frequencies and acoustic activity.
4. **AI Experimentation Layer:** Includes NumPy-based autoencoder simulations for anomaly evaluation.
5. **Monitoring Layer:** Combines detection results into an overall monitoring status.
6. **Reporting and Logging Layer:** Stores detection reports and structured JSON log events.
7. **Dashboard Layer:** Visualizes detection results and analytics using Streamlit and Plotly.

## 3. Technologies Used

- Python
- NumPy
- SciPy
- SoundFile
- Matplotlib
- Streamlit
- Plotly
- Pandas
- Git and GitHub
- Python unittest framework

## 4. Project Structure

```text
AETHERHOUND/
│
├── backend/
│   ├── acoustic_detector.py
│   ├── main.py
│   ├── rf_detector.py
│   ├── rf_test.py
│   ├── risk_engine.py
│   └── signal_processor.py
│
├── dashboard/
│   └── app.py
│
├── dataset/
│   ├── acoustic/
│   └── rf/
│
├── documentation/
│   └── Week1_Progress.md
│
├── logs/
│
├── models/
│
├── reports/
│   └── spectrograms/
│
├── simulation/
│   ├── rf_anomaly_detector.py
│   ├── acoustic_anomaly_detector.py
│   ├── combined_monitor.py
│   ├── unified_pipeline.py
│   ├── autoencoder_detector.py
│   ├── acoustic_autoencoder.py
│   ├── ai_combined_monitor.py
│   ├── autoencoder_evaluation.py
│   └── event_logger.py
│
├── tests/
│   ├── test_autoencoder_evaluation.py
│   ├── test_detection_reliability.py
│   └── test_event_logger.py
│
├── requirements.txt
└── README.md
```

## 5. Detection Methodology

### RF Anomaly Detection

The RF simulation analyzes signal samples using Fast Fourier Transform (FFT).

The detector examines frequency peaks and identifies suspicious activity around a configurable target frequency.

The current experimental configuration includes a suspicious frequency near 250 Hz.

### Acoustic Anomaly Detection

The acoustic detector analyzes audio samples using spectrogram-based frequency analysis.

It monitors activity within a configurable target frequency band and evaluates energy levels and pulse activity.

The current simulation uses a target band of 950–1050 Hz.

### Autoencoder-Based Anomaly Analysis

The project includes NumPy-based experimental autoencoder implementations for RF and acoustic data.

These modules calculate reconstruction errors and compare normal and suspicious samples to evaluate anomaly detection behavior.

### Combined Monitoring

The monitoring layer combines RF and acoustic detection statuses to produce an overall result.

## 6. SOC Dashboard

The Streamlit dashboard provides an interactive monitoring interface.

Features include:

- Command Center overview
- RF Intelligence visualization
- Acoustic Intelligence visualization
- Threat distribution charts
- RF frequency analysis
- Acoustic energy visualization
- Data tables and filtering
- Report-based monitoring

## 7. Installation

Clone the repository:

```bash
git clone https://github.com/artij07/Air-Gapped-RF-Acoustic-Covert-Channel-Detector.git
```

Navigate into the project directory:

```bash
cd Air-Gapped-RF-Acoustic-Covert-Channel-Detector
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## 8. Running the Project

Run the unified detection pipeline:

```bash
python simulation/unified_pipeline.py
```

Launch the SOC dashboard:

```bash
python -m streamlit run dashboard/app.py
```

## 9. Running Automated Tests

Run the event logger tests:

```bash
python -m unittest tests.test_event_logger -v
```

Run detection reliability tests:

```bash
python -m unittest tests.test_detection_reliability -v
```

Run autoencoder evaluation tests:

```bash
python -m unittest tests.test_autoencoder_evaluation -v
```

Run all three test modules together:

```bash
python -m unittest tests.test_event_logger tests.test_detection_reliability tests.test_autoencoder_evaluation -v
```

The recorded combined test run completed successfully with 12 passing tests.

## 10. Reports and Logging

The project stores generated outputs in the `reports/` directory, including:

- RF detection reports
- Acoustic detection reports
- Combined monitoring reports
- Signal visualization and spectrogram outputs
- Autoencoder evaluation reports

Structured event logging is implemented in `simulation/event_logger.py`. Events include timestamps, severity levels, subsystem information, detection status, and optional details.

## 11. Current Limitations

- The current implementation uses synthetic datasets.
- No physical HackRF or SDR hardware is integrated.
- No Raspberry Pi deployment is included.
- No physical ultrasonic microphone integration is included.
- Results have not been validated in real-world air-gapped environments.
- Detection performance on real-world covert channels remains to be evaluated.

## 12. Future Scope

- Integrate physical SDR hardware for RF monitoring.
- Add Raspberry Pi-based edge deployment.
- Integrate ultrasonic microphones for acoustic monitoring.
- Evaluate detection algorithms using real-world datasets.
- Improve model training and anomaly detection performance.
- Add real-time monitoring and alerting capabilities.

## 13. Conclusion

AETHERHOUND demonstrates a modular software simulation for investigating suspicious RF and acoustic signal activity in air-gapped environments.

It combines signal processing, experimental anomaly detection, unified monitoring, structured reporting, automated testing, and dashboard visualization into one project.

---

**Project:** AETHERHOUND  
**Domain:** Cybersecurity | Signal Processing | Anomaly Detection  
**Repository:** https://github.com/artij07/Air-Gapped-RF-Acoustic-Covert-Channel-Detector

## Final Project Status

The unified RF and acoustic detection pipeline was tested successfully using synthetic normal and suspicious datasets. Automated tests verified event logging, detection reliability, and autoencoder evaluation. The project includes an interactive Streamlit SOC dashboard, generated detection reports, spectrogram visualizations, and structured JSON event logs.

