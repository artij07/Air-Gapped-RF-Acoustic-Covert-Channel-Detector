
import json
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "dataset" / "acoustic"
REPORTS = ROOT / "reports"

WINDOW = 256
HIDDEN = 32


def load_audio(filename):
    audio, _ = sf.read(DATA / filename)
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    usable = len(audio) // WINDOW * WINDOW
    return audio[:usable].reshape(-1, WINDOW)


def train_autoencoder(x, epochs=150, lr=0.001):
    rng = np.random.default_rng(42)

    w1 = rng.normal(0, 0.05, (WINDOW, HIDDEN))
    w2 = rng.normal(0, 0.05, (HIDDEN, WINDOW))
    b1 = np.zeros(HIDDEN)
    b2 = np.zeros(WINDOW)

    for _ in range(epochs):
        hidden = np.tanh(x @ w1 + b1)
        output = hidden @ w2 + b2
        error = output - x

        d2 = error / len(x)
        dw2 = hidden.T @ d2
        db2 = d2.sum(axis=0)

        dh = (d2 @ w2.T) * (1 - hidden ** 2)
        dw1 = x.T @ dh
        db1 = dh.sum(axis=0)

        w2 -= lr * dw2
        b2 -= lr * db2
        w1 -= lr * dw1
        b1 -= lr * db1

    return w1, w2, b1, b2


def get_errors(x, model):
    w1, w2, b1, b2 = model
    reconstructed = np.tanh(x @ w1 + b1) @ w2 + b2
    return np.mean((x - reconstructed) ** 2, axis=1)


def main():
    normal = load_audio("normal_audio.wav")
    suspicious = load_audio("suspicious_audio.wav")

    scale = max(float(np.std(normal)), 1e-8)
    normal = normal / scale
    suspicious = suspicious / scale

    model = train_autoencoder(normal)

    normal_errors = get_errors(normal, model)
    suspicious_errors = get_errors(suspicious, model)

    threshold = float(
        normal_errors.mean() + 3 * normal_errors.std()
    )

    normal_ratio = float(np.mean(normal_errors > threshold))
    suspicious_ratio = float(np.mean(suspicious_errors > threshold))

    results = {
        "model": "NumPy Acoustic Autoencoder",
        "threshold": threshold,
        "normal_audio": {
            "status": "SUSPICIOUS" if normal_ratio > 0.05 else "NORMAL",
            "mean_error": float(normal_errors.mean()),
            "anomaly_ratio": normal_ratio
        },
        "suspicious_audio": {
            "status": "SUSPICIOUS" if suspicious_ratio > 0.05 else "NORMAL",
            "mean_error": float(suspicious_errors.mean()),
            "anomaly_ratio": suspicious_ratio
        }
    }

    REPORTS.mkdir(exist_ok=True)
    with open(REPORTS / "acoustic_autoencoder_report.json", "w") as f:
        json.dump(results, f, indent=4)

    print(json.dumps(results, indent=4))


if __name__ == "__main__":
    main()
