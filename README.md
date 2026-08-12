# dataset-quality-auditor

## Purpose

Read-only dataset quality auditor for CSV and JSONL training data.

## Install

```bash
python -m pip install -e .[dev]
```

## Quick Start

```bash
dataset-audit examples/training-data.csv --label label
```

Expected output is JSON with row count, duplicate row count, per-column reports, and optional label balance.

## Python API

```python
import pandas as pd
from dataset_quality_auditor import audit_frame

frame = pd.DataFrame({"text": ["a", None], "label": ["yes", "no"]})
print(audit_frame(frame, label_column="label").to_dict())
```

## Metrics

- Missing values per column.
- Unique counts and inferred string/number dtype.
- Duplicate rows.
- Label balance.
- IQR numeric outlier count with zero-IQR handling.

## Configuration and Options

- `--label COLUMN` enables class-balance reporting for a label column.
- CSV and JSONL inputs are loaded into pandas DataFrames before auditing.
- The Python API accepts an existing `pandas.DataFrame` through `audit_frame`.

## Limitations and Safety

The auditor reports structural and lexical metrics only; it does not prove a dataset is unbiased or fit for training. It only reads input files and prints reports. It never modifies datasets.
