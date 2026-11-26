
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "dataset" / "rf"
REPORTS = ROOT / "reports"


def load_signal(filename):
    values = np.loadtxt(DATA / filename, delimiter=",", skiprows=1)
    return values.astype(np.float64)


def create_windows(signal, size=100):
    usable = len(signal) // size * size
    return signal[:usable].reshape(-1, size)


def train_autoencoder(normal_windows, epochs=200, lr=0.01):
    # Small NumPy autoencoder: 100 -> 16 -> 100
    rng = np.random.default_rng(42)
    W1 = rng.normal(0, 0.05, (100, 16))
    W2 = rng.normal(0, 0.05, (16, 100))
    b1 = np.zeros(16)
    b2 = np.zeros(100)

    for _ in range(epochs):
        hidden = np.tanh(normal_windows @ W1 + b1)
        output = hidden @ W2 + b2
        error = output - normal_windows

        dW2 = hidden.T @ error / len(normal_windows)
        db2 = error.mean(axis=0)
        dh = (error @ W2.T) * (1 - hidden ** 2)
        dW1 = normal_windows.T @ dh / len(normal_windows)
        db1 = dh.mean(axis=0)

        W2 -= lr * dW2
        b2 -= lr * db2
        W1 -= lr * dW1
        b1 -= lr * db1

    return W1, W2, b1, b2


def reconstruction_error(windows, model):
    W1, W2, b1, b2 = model
    reconstructed = np.tanh(windows @ W1 + b1) @ W2 + b2
    return np.mean((windows - reconstructed) ** 2, axis=1)


def main():
    normal = load_signal("normal_rf.csv")
    suspicious = load_signal("suspicious_rf.csv")

    normal_windows = create_windows(normal)
    suspicious_windows = create_windows(suspicious)

    model = train_autoencoder(normal_windows)
    normal_errors = reconstruction_error(normal_windows, model)
    suspicious_errors = reconstruction_error(suspicious_windows, model)

    threshold = float(normal_errors.mean() + 3 * normal_errors.std())

    results = {
        "model": "NumPy Autoencoder",
        "threshold": threshold,
        "normal_rf": {
            "status": "SUSPICIOUS" if np.mean(normal_errors) > threshold else "NORMAL",
            "mean_error": float(np.mean(normal_errors))
        },
        "suspicious_rf": {
            "status": "SUSPICIOUS" if np.mean(suspicious_errors) > threshold else "NORMAL",
            "mean_error": float(np.mean(suspicious_errors))
        }
    }

    REPORTS.mkdir(exist_ok=True)
    with open(REPORTS / "autoencoder_report.json", "w") as f:
        json.dump(results, f, indent=4)

    print(json.dumps(results, indent=4))


if __name__ == "__main__":
    main()
