# OT AI Anomaly Detection Demo

A small, safe portfolio demo showing how AI-style anomaly detection can support OT security monitoring.

**Safety first:** all data is synthetic. This project does not connect to, scan, or control any real PLC, SCADA, DCS, or critical-infrastructure system. It is a lab/twin-style learning demo only.

## What it does
1. Simulates OT sensor telemetry: temperature, pressure, vibration, and Modbus-like request rate.
2. Injects labelled anomalies: sensor drift, pressure spike, vibration burst, and request-rate flood.
3. Detects anomalies with a rolling z-score baseline plus simple OT safety rules.
4. Writes alerts to `data/alerts.json` with severity, reason, and recommended operator action.

## Architecture
```mermaid
flowchart LR
  A[Synthetic OT telemetry simulator] --> B[Rolling baseline detector]
  B --> C[Alert scoring and explanation]
  C --> D[alerts.json]
  D --> E[Go API]
  E --> F[React operator dashboard]
```

## Run it
```bash
python3 src/demo.py --minutes 180 --seed 42
cat data/alerts.json
```

## Test it
```bash
python3 -m unittest discover -s tests -v
```

## Go API (v0.2)
```bash
python3 src/demo.py --minutes 180 --seed 42
go run ./cmd/api
curl http://localhost:8080/health
curl http://localhost:8080/assets
curl http://localhost:8080/alerts
go test ./...
```

## React operator dashboard (v0.3)
```bash
python3 src/demo.py --minutes 180 --seed 42
go run ./cmd/api
cd dashboard
npm install
npm run dev
```
Open http://localhost:5173. The dashboard shows the asset, four telemetry trend charts with alert markers, severity filtering, and a click-through explanation with the recommended operator action. If the Go API is not running, it falls back to clearly labelled sample data.

## Roadmap
- v0.1 Python simulator + detector + tests (done)
- v0.2 Go API serving `/health`, `/alerts`, `/assets`, `/readings` (done)
- v0.3 React operator dashboard with asset list, trend charts, alert explanation (done)
- v0.4 Isolation Forest model + evaluation report + Docker (done)
- v0.5 Public OT/ICS dataset ingest (done, see docs/public-dataset.md)

## Why this matters for OT security
OT defenders need detection that explains itself: what changed, how far from baseline, which asset, and what the operator should check first. This demo focuses on that explanation layer, not just a model score.

## Licence
MIT

## Model evaluation (v0.4)
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/model.py
cat docs/evaluation-report.md
docker compose up --build
```
