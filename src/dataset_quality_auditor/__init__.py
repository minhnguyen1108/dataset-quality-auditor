from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd


@dataclass
class ColumnReport:
    name: str
    dtype: str
    missing_count: int
    unique_count: int
    outlier_count: int


@dataclass
class DatasetReport:
    rows: int
    duplicate_rows: int
    columns: list[ColumnReport]
    label_balance: dict[str, int] | None

    def to_dict(self) -> dict:
        return {"rows": self.rows, "duplicate_rows": self.duplicate_rows, "columns": [asdict(c) for c in self.columns], "label_balance": self.label_balance}


def _is_missing(value) -> bool:
    return bool(pd.isna(value)) or value == ""


def _numbers(values: list) -> list[float]:
    out = []
    for value in values:
        if _is_missing(value):
            continue
        try:
            out.append(float(value))
        except ValueError:
            return []
    return out


def _outliers(numbers: list[float]) -> int:
    if len(numbers) < 4:
        return 0
    values = sorted(numbers)
    q1 = pd.Series(values).quantile(0.25)
    q3 = pd.Series(values).quantile(0.75)
    iqr = q3 - q1
    if iqr == 0:
        return sum(1 for value in values if value != q1)
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return sum(1 for value in values if value < low or value > high)


def audit_rows(rows: list[dict], label_column: str | None = None) -> DatasetReport:
    return audit_frame(pd.DataFrame(rows), label_column)


def audit_frame(frame: pd.DataFrame, label_column: str | None = None) -> DatasetReport:
    if label_column and label_column not in frame.columns:
        raise ValueError(f"label column not found: {label_column}")
    names = list(frame.columns)
    duplicate_rows = int(frame.duplicated().sum())
    columns = []
    for name in names:
        values = frame[name].tolist()
        nums = _numbers(values)
        columns.append(ColumnReport(name, "number" if nums else "string", sum(1 for v in values if _is_missing(v)), len(set(values)), _outliers(nums)))
    balance = dict(Counter(str(value) for value in frame[label_column].tolist())) if label_column else None
    return DatasetReport(len(frame), duplicate_rows, columns, balance)


def load_frame(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".jsonl":
        return pd.DataFrame([json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()])
    return pd.read_csv(path)


def load_rows(path: Path) -> list[dict]:
    return load_frame(path).to_dict(orient="records")
