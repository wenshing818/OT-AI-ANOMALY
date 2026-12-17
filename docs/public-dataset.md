# Public OT/ICS Dataset Ingest

Use public datasets only. Never use production customer traffic.

## Recommended public datasets
- HAI (HIL-based Augmented ICS Security), public GitHub:
  https://github.com/icsdataset/hai
- BATADAL water distribution attack dataset:
  https://www.batadal.net/index.html
- SWaT / WADI (SUTD iTrust, request access):
  https://www.sutd.edu.sg/itrust/itrust-labs/datasets/dataset-characteristics/swat

## Run ingest + evaluation
Download a CSV from one of the public datasets above, note its label
column name, then:

```bash
.venv/bin/python src/ingest.py --csv path/to/dataset.csv --label attack
```

The script auto-selects numeric feature columns, trains an Isolation
Forest baseline on normal rows only, and reports precision, recall, and
false-positive rate against the dataset labels.

## Reporting rule
Always state dataset name, version, label column, and row count with any
metric. Public testbed results do not transfer directly to a live site.
