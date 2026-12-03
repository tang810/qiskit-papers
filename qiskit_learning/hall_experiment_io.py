"""Validation and provenance gates for prospective Hall-experiment summaries.

This module deliberately does not communicate with laboratory equipment.  It
turns a technician-produced measurement summary into either (a) an auditable
input for a planning model or (b) a list of reasons why human review is
required.  Figure-level and numerical-reference data are supported by the
generic learner, but cannot pass the prospective-experiment gate.
"""
from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np


BASE_COLUMNS = {
    "interaction", "synthetic_tunnelling", "flux", "hall_imbalance",
    "standard_error", "shots",
}
PROSPECTIVE_COLUMNS = BASE_COLUMNS | {
    "run_id", "timestamp_utc", "source", "calibration_id", "raw_data_uri",
    "quality_flag", "density", "time",
}
VALID_SOURCES = {
    "prospective_experiment", "historical_experiment", "figure_level_processed",
    "numerical_reference", "synthetic",
}
VALID_QUALITY_FLAGS = {"accepted", "rejected", "needs_review"}


@dataclass(frozen=True)
class MeasurementIssue:
    row: int
    field: str
    message: str


@dataclass(frozen=True)
class MeasurementQualityReport:
    input_path: str
    sha256: str
    total_rows: int
    valid_rows: int
    strict_prospective: bool
    issues: tuple[MeasurementIssue, ...]

    @property
    def passed(self) -> bool:
        return not self.issues and self.total_rows > 0

    def as_dict(self) -> dict[str, Any]:
        return {
            "input_path": self.input_path,
            "sha256": self.sha256,
            "total_rows": self.total_rows,
            "valid_rows": self.valid_rows,
            "strict_prospective": self.strict_prospective,
            "passed": self.passed,
            "issues": [asdict(issue) for issue in self.issues],
        }


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _finite_float(row: dict[str, str], name: str, issues: list[MeasurementIssue], line: int) -> float | None:
    try:
        value = float(row[name])
    except (KeyError, TypeError, ValueError):
        issues.append(MeasurementIssue(line, name, "must be a number")); return None
    if not np.isfinite(value):
        issues.append(MeasurementIssue(line, name, "must be finite")); return None
    return value


def _valid_timestamp(value: str) -> bool:
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return False
    return True


def validate_measurement_csv(path: str | Path, *, strict_prospective: bool = False) -> MeasurementQualityReport:
    """Validate measurement summaries without changing them.

    Strict mode is the gate for a prospective campaign.  Every row must be an
    accepted prospective measurement and link to its run, calibration and raw
    data location.  It intentionally rejects processed figure data.
    """
    source_path = Path(path)
    issues: list[MeasurementIssue] = []
    with source_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fields = set(reader.fieldnames or [])
        required = PROSPECTIVE_COLUMNS if strict_prospective else BASE_COLUMNS
        missing = sorted(required - fields)
        if missing:
            issues.append(MeasurementIssue(1, "header", f"missing required columns: {', '.join(missing)}"))
        rows = list(reader)
    valid_rows = 0
    for line, row in enumerate(rows, start=2):
        before = len(issues)
        interaction = _finite_float(row, "interaction", issues, line)
        tunnelling = _finite_float(row, "synthetic_tunnelling", issues, line)
        flux = _finite_float(row, "flux", issues, line)
        _finite_float(row, "hall_imbalance", issues, line)
        standard_error = _finite_float(row, "standard_error", issues, line)
        if interaction is not None and interaction < 0:
            issues.append(MeasurementIssue(line, "interaction", "must be non-negative"))
        if tunnelling is not None and tunnelling <= 0:
            issues.append(MeasurementIssue(line, "synthetic_tunnelling", "must be positive"))
        if strict_prospective:
            density = _finite_float(row, "density", issues, line)
            if density is not None and density <= 0:
                issues.append(MeasurementIssue(line, "density", "must be positive"))
        if flux is not None and flux == 0:
            issues.append(MeasurementIssue(line, "flux", "must be nonzero for a signed Hall-response measurement"))
        if standard_error is not None and standard_error <= 0:
            issues.append(MeasurementIssue(line, "standard_error", "must be positive"))
        try:
            shots = int(row.get("shots", ""))
            if shots <= 0:
                raise ValueError
        except ValueError:
            issues.append(MeasurementIssue(line, "shots", "must be a positive integer"))
        if strict_prospective or ("time" in row and row["time"] not in (None, "")):
            time = _finite_float(row, "time", issues, line)
            if time is not None and time < 0:
                issues.append(MeasurementIssue(line, "time", "must be non-negative"))
        if strict_prospective:
            if row.get("source") != "prospective_experiment":
                issues.append(MeasurementIssue(line, "source", "must be prospective_experiment in strict mode"))
            if not row.get("run_id", "").strip():
                issues.append(MeasurementIssue(line, "run_id", "must identify the apparatus run"))
            if not _valid_timestamp(row.get("timestamp_utc", "")):
                issues.append(MeasurementIssue(line, "timestamp_utc", "must be an ISO-8601 timestamp"))
            if not row.get("calibration_id", "").strip():
                issues.append(MeasurementIssue(line, "calibration_id", "must identify the calibration used"))
            if not row.get("raw_data_uri", "").strip():
                issues.append(MeasurementIssue(line, "raw_data_uri", "must identify the raw-data location"))
            if row.get("quality_flag") != "accepted":
                issues.append(MeasurementIssue(line, "quality_flag", "must be accepted after human quality review"))
        else:
            source = row.get("source", "")
            if source and source not in VALID_SOURCES:
                issues.append(MeasurementIssue(line, "source", f"unknown source {source!r}"))
            flag = row.get("quality_flag", "")
            if flag and flag not in VALID_QUALITY_FLAGS:
                issues.append(MeasurementIssue(line, "quality_flag", f"unknown quality flag {flag!r}"))
        if len(issues) == before:
            valid_rows += 1
    return MeasurementQualityReport(str(source_path), _sha256(source_path), len(rows), valid_rows,
                                    strict_prospective, tuple(issues))


def write_quality_report(input_csv: str | Path, output_json: str | Path, *, strict_prospective: bool = False) -> MeasurementQualityReport:
    """Write an auditable, content-addressed QC report and return it."""
    report = validate_measurement_csv(input_csv, strict_prospective=strict_prospective)
    output_path = Path(output_json)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report.as_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report
