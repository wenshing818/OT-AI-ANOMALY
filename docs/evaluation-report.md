# Evaluation Report — OT AI Anomaly Detection

Synthetic data only. Labels are injected anomalies from the simulator.

- Readings: 600
- Injected anomalies: 28
- True positives: 8
- False positives: 11
- False negatives: 20
- Precision: 0.421
- Recall: 0.286
- False-positive rate: 0.019
- Model: IsolationForest(contamination=0.02)
- Features: temperature_c, pressure_bar, vibration_mm_s, request_rate

Interpretation: this checks the pipeline end to end. Real OT deployment
needs site-specific baselines, labelled incidents, and operator feedback
before any precision/recall claim is meaningful.
