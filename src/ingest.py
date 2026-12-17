"""Ingest a public OT/ICS CSV dataset and evaluate anomaly detection.

Example (HAI, BATADAL, or any public CSV with numeric features + a label):
  python3 src/ingest.py --csv path/to/dataset.csv --label attack
  python3 src/ingest.py --csv https://example.org/dataset.csv --label label

Only use public datasets. Never point this at production customer traffic.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import urllib.request
from pathlib import Path

from sklearn.ensemble import IsolationForest
from sklearn.metrics import confusion_matrix, precision_score, recall_score


def load_rows(source: str) -> list[dict]:
    if source.startswith(("http://", "https://")):
        with urllib.request.urlopen(source, timeout=60) as response:
            text = response.read().decode("utf-8", errors="replace")
    else:
        text = Path(source).read_text(errors="replace")
    return list(csv.DictReader(io.StringIO(text)))


def evaluate(rows: list[dict], label: str, max_rows: int = 20000) -> dict:
    rows = rows[:max_rows]
    if not rows or label not in rows[0]:
        raise ValueError(f"label column {label!r} not found; columns: {list(rows[0]) if rows else []}")
    features = []
    for column in rows[0]:
        if column == label:
            continue
        try:
            [float(r[column]) for r in rows[:50] if r[column] not in ("", None)]
            features.append(column)
        except ValueError:
            continue
    if not features:
        raise ValueError("no numeric feature columns found")

    x, y = [], []
    for row in rows:
        try:
            x.append([float(row[f] or 0) for f in features])
            y.append(1 if str(row[label]).strip().lower() in ("1", "true", "attack", "anomaly") else 0)
        except ValueError:
            continue

    normal = [row for row, label_value in zip(x, y) if label_value == 0]
    if len(normal) < 50:
        raise ValueError("need at least 50 normal rows to train the baseline")
    model = IsolationForest(contamination=0.02, random_state=42)
    model.fit(normal)
    y_pred = [1 if p == -1 else 0 for p in model.predict(x)]
    tn, fp, fn, tp = confusion_matrix(y, y_pred, labels=[0, 1]).ravel()
    return {
        "rows": len(x),
        "features": features,
        "label_column": label,
        "anomalies": int(sum(y)),
        "true_positives": int(tp),
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "precision": round(float(precision_score(y, y_pred, zero_division=0)), 3),
        "recall": round(float(recall_score(y, y_pred, zero_division=0)), 3),
        "false_positive_rate": round(float(fp / (fp + tn)) if fp + tn else 0.0, 3),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True, help="local path or public https URL")
    parser.add_argument("--label", required=True, help="label/attack column name")
    args = parser.parse_args()
    result = evaluate(load_rows(args.csv), args.label)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
