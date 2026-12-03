"""Content-addressed frozen holdouts for Hall-response model evaluation."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

from hall_active_learning import HallObservation, evaluate_holdout, load_observations_csv


def file_sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def freeze_interaction_window_holdout(path: str | Path, lower: float, upper: float) -> dict[str, Any]:
    """Freeze rows in a predeclared U/t_x interval as a test set.

    Row indices refer to zero-based data rows (the header is not counted), so
    they are stable across operating systems.  The file hash prevents silently
    reusing a split after its measurements or labels change.
    """
    if lower > upper:
        raise ValueError("holdout lower bound must not exceed upper bound")
    source = Path(path)
    with source.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("CSV contains no data rows")
    try:
        held_out = [i for i, row in enumerate(rows) if lower <= float(row["interaction"]) <= upper]
    except (KeyError, ValueError) as error:
        raise ValueError("CSV needs numeric interaction values") from error
    train = [i for i in range(len(rows)) if i not in set(held_out)]
    if len(held_out) < 3 or len(train) < 3:
        raise ValueError("frozen evaluation needs at least three train and three held-out rows")
    return {"schema_version": 1, "input_path": str(source), "input_sha256": file_sha256(source),
            "split_kind": "interaction_window", "interaction_window": [lower, upper],
            "data_rows": len(rows), "train_row_indices": train, "held_out_row_indices": held_out,
            "warning": "Freeze this manifest before model selection; changing the input CSV invalidates it."}


def evaluate_frozen_holdout(path: str | Path, manifest_path: str | Path) -> dict[str, Any]:
    """Verify a frozen manifest and evaluate constrained/unconstrained GPs."""
    source, manifest_file = Path(path), Path(manifest_path)
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1:
        raise ValueError("unsupported holdout manifest schema")
    if manifest.get("input_sha256") != file_sha256(source):
        raise ValueError("input CSV hash differs from frozen manifest; refusing evaluation")
    observations: list[HallObservation] = load_observations_csv(source)
    train_indices, test_indices = manifest.get("train_row_indices", []), manifest.get("held_out_row_indices", [])
    all_indices = set(range(len(observations)))
    if set(train_indices) | set(test_indices) != all_indices or set(train_indices) & set(test_indices):
        raise ValueError("manifest row indices do not form a non-overlapping partition of the CSV")
    train, test = [observations[i] for i in train_indices], [observations[i] for i in test_indices]
    return {"input_sha256": manifest["input_sha256"], "manifest_path": str(manifest_file),
            "split_kind": manifest["split_kind"], "interaction_window": manifest["interaction_window"],
            "train_rows": len(train), "held_out_rows": len(test),
            "flux_odd_constrained": evaluate_holdout(train, test, enforce_flux_odd=True),
            "unconstrained_ablation": evaluate_holdout(train, test, enforce_flux_odd=False),
            "warning": "Frozen offline evaluation only; it is not prospective experimental validation."}
