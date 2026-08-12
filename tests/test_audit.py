import pandas as pd
import pytest

from dataset_quality_auditor import audit_frame, load_frame


def test_reports_missing_duplicates_imbalance_and_outliers():
    frame = pd.DataFrame(
        {"text": ["a", "a", None, "b"], "label": ["yes", "yes", "yes", "no"], "score": [1, 1, 100, 2]}
    )
    report = audit_frame(frame, label_column="label")
    assert report.rows == 4
    assert report.duplicate_rows == 1
    assert report.label_balance == {"yes": 3, "no": 1}
    assert next(c for c in report.columns if c.name == "text").missing_count == 1
    assert next(c for c in report.columns if c.name == "score").outlier_count == 1


def test_loaders_return_dataframes_and_reject_missing_label(tmp_path):
    path = tmp_path / "data.jsonl"
    path.write_text('{"text":"a","label":"yes"}\n{"text":"b","label":"no"}\n', encoding="utf-8")
    frame = load_frame(path)
    assert list(frame.columns) == ["text", "label"]
    with pytest.raises(ValueError, match="label column"):
        audit_frame(frame, label_column="missing")
