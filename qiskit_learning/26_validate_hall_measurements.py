"""Validate Hall-measurement CSV provenance and data-quality gates."""
from __future__ import annotations

import argparse
import json

from hall_experiment_io import write_quality_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a Hall-response measurement summary; never controls apparatus.")
    parser.add_argument("csv", help="measurement-summary CSV")
    parser.add_argument("--strict-prospective", action="store_true",
                        help="require run/raw-data/calibration provenance and accepted human QC")
    parser.add_argument("--report", default="results/hall_measurement_qc.json", help="JSON audit report path")
    args = parser.parse_args()
    report = write_quality_report(args.csv, args.report, strict_prospective=args.strict_prospective)
    print(json.dumps(report.as_dict(), indent=2, ensure_ascii=False))
    if not report.passed:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
