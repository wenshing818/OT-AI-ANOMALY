"""Synthetic OT telemetry anomaly detection demo.

No real OT system is contacted. Data is generated locally for learning.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Reading:
    minute: int
    asset: str
    temperature_c: float
    pressure_bar: float
    vibration_mm_s: float
    request_rate: float
    injected_anomaly: str | None = None


@dataclass
class Alert:
    minute: int
    asset: str
    severity: str
    metric: str
    value: float
    baseline_mean: float
    z_score: float
    reason: str
    recommended_action: str


def simulate(minutes: int = 180, seed: int = 42) -> list[Reading]:
    rng = random.Random(seed)
    readings: list[Reading] = []
    for minute in range(minutes):
        anomaly = None
        temp = 62 + 2 * math.sin(minute / 25) + rng.gauss(0, 0.7)
        pressure = 5.2 + 0.15 * math.sin(minute / 31) + rng.gauss(0, 0.08)
        vibration = 2.1 + rng.gauss(0, 0.25)
        requests = 120 + rng.gauss(0, 9)

        if 70 <= minute < 82:
            anomaly = "sensor_drift"
            temp += (minute - 69) * 1.4
        elif minute in (105, 106):
            anomaly = "pressure_spike"
            pressure += 1.5
        elif 132 <= minute < 138:
            anomaly = "vibration_burst"
            vibration += 3.4
        elif 155 <= minute < 163:
            anomaly = "request_rate_flood"
            requests += 260

        readings.append(
            Reading(
                minute=minute,
                asset="PLC-LAB-01",
                temperature_c=round(temp, 2),
                pressure_bar=round(pressure, 3),
                vibration_mm_s=round(max(vibration, 0), 2),
                request_rate=round(max(requests, 0), 1),
                injected_anomaly=anomaly,
            )
        )
    return readings


METRICS = {
    "temperature_c": "Check cooling, sensor calibration, and recent process changes.",
    "pressure_bar": "Verify pressure relief path and compare with a redundant sensor.",
    "vibration_mm_s": "Inspect rotating equipment and check for mechanical looseness.",
    "request_rate": "Check for scanning/flooding source and review firewall/allow-list rules.",
}


def detect(readings: list[Reading], window: int = 30, threshold: float = 3.5) -> list[Alert]:
    alerts: list[Alert] = []
    for metric, action in METRICS.items():
        values = [getattr(r, metric) for r in readings]
        for i, reading in enumerate(readings):
            if i < window:
                continue
            baseline = values[i - window : i]
            mean = statistics.mean(baseline)
            stdev = statistics.pstdev(baseline) or 0.001
            value = values[i]
            z = (value - mean) / stdev
            if abs(z) >= threshold:
                severity = "high" if abs(z) >= 6 else "medium"
                alerts.append(
                    Alert(
                        minute=reading.minute,
                        asset=reading.asset,
                        severity=severity,
                        metric=metric,
                        value=value,
                        baseline_mean=round(mean, 3),
                        z_score=round(z, 2),
                        reason=f"{metric} moved {abs(z):.1f} sigma from its rolling baseline.",
                        recommended_action=action,
                    )
                )
    return sorted(alerts, key=lambda a: (a.minute, a.metric))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minutes", type=int, default=180)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="data/alerts.json")
    args = parser.parse_args()

    readings = simulate(args.minutes, args.seed)
    alerts = detect(readings)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    readings_output = output.with_name("readings.json")
    readings_output.write_text(
        json.dumps(
            {
                "asset": "PLC-LAB-01",
                "synthetic_data": True,
                "readings": [asdict(r) for r in readings],
            },
            indent=2,
        )
        + "\n"
    )
    output.write_text(
        json.dumps(
            {
                "asset": "PLC-LAB-01",
                "synthetic_data": True,
                "readings": len(readings),
                "alerts": [asdict(a) for a in alerts],
            },
            indent=2,
        )
        + "\n"
    )
    print(f"Generated {len(readings)} synthetic readings")
    print(f"Detected {len(alerts)} alerts -> {output}")
    for alert in alerts[:10]:
        print(f"[{alert.severity}] minute {alert.minute} {alert.metric} z={alert.z_score}")


if __name__ == "__main__":
    main()
