"""Isolation Forest anomaly model + evaluation on synthetic OT telemetry.

Labels come from injected anomalies in the simulator, so precision/recall
here measure detection of known injected events, not real-world performance.
"""
from __future__ import annotations

import json
from pathlib import Path

from sklearn.ensemble import IsolationForest
from sklearn.metrics import confusion_matrix, precision_score, recall_score

from demo import simulate

FEATURES = ["temperature_c", "pressure_bar", "vibration_mm_s", "request_rate"]


def evaluate(minutes: int = 600, seed: int = 42) -> dict:
    readings = simulate(minutes, seed)
    x = [[getattr(r, f) for f in FEATURES] for r in readings]
    y_true = [1 if r.injected_anomaly else 0 for r in readings]

    # Train on a separate normal-only synthetic baseline (different seed,
    # anomalies stripped by using only unlabelled readings from a long run).
    baseline = [r for r in simulate(3000, seed + 1000) if not r.injected_anomaly]
    x_train = [[getattr(r, f) for f in FEATURES] for r in baseline]
    model = IsolationForest(contamination=0.02, random_state=seed)
    model.fit(x_train)
    predictions = model.predict(x)
    y_pred = [1 if p == -1 else 0 for p in predictions]

    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "synthetic_data": True,
        "readings": minutes,
        "injected_anomalies": int(sum(y_true)),
        "true_positives": int(tp),
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "true_negatives": int(tn),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 3),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 3),
        "false_positive_rate": round(float(fp / (fp + tn)) if fp + tn else 0.0, 3),
        "features": FEATURES,
        "model": "IsolationForest(contamination=0.02)",
        "note": "Synthetic injected labels only; not a real-world performance claim.",
    }


def main() -> None:
    result = evaluate()
    Path("data").mkdir(exist_ok=True)
    Path("data/evaluation.json").write_text(json.dumps(result, indent=2) + "\n")
    report = f"""# Evaluation Report — OT AI Anomaly Detection

Synthetic data only. Labels are injected anomalies from the simulator.

- Readings: {result['readings']}
- Injected anomalies: {result['injected_anomalies']}
- True positives: {result['true_positives']}
- False positives: {result['false_positives']}
- False negatives: {result['false_negatives']}
- Precision: {result['precision']}
- Recall: {result['recall']}
- False-positive rate: {result['false_positive_rate']}
- Model: {result['model']}
- Features: {', '.join(result['features'])}

Interpretation: this checks the pipeline end to end. Real OT deployment
needs site-specific baselines, labelled incidents, and operator feedback
before any precision/recall claim is meaningful.
"""
    Path("docs/evaluation-report.md").write_text(report)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
