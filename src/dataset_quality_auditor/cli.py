from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import audit_frame, load_frame


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--label")
    parser.add_argument("--format", choices=["json", "markdown"], default="json")
    args = parser.parse_args()
    try:
        report = audit_frame(load_frame(Path(args.path)), args.label)
    except (OSError, ValueError) as exc:
        print(str(exc), file=__import__("sys").stderr)
        raise SystemExit(2) from exc
    if args.format == "markdown":
        print(f"# Dataset report\n\nRows: {report.rows}\nDuplicates: {report.duplicate_rows}")
    else:
        print(json.dumps(report.to_dict()))


if __name__ == "__main__":
    main()
