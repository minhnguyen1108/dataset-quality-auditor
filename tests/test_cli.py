import json
import subprocess
import sys


def test_cli_reports_json(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("text,label\na,yes\na,yes\n,no\n", encoding="utf-8")
    result = subprocess.run([sys.executable, "-m", "dataset_quality_auditor.cli", str(path), "--label", "label"], text=True, capture_output=True, check=False)
    assert result.returncode == 0
    assert json.loads(result.stdout)["duplicate_rows"] == 1


def test_cli_rejects_missing_label(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("text,label\na,yes\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "dataset_quality_auditor.cli", str(path), "--label", "missing"],
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 2
