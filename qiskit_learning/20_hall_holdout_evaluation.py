"""Perform a deterministic, read-only holdout evaluation on completed Hall CSV data."""
from __future__ import annotations

import argparse
import json
import numpy as np

from hall_active_learning import evaluate_holdout, load_observations_csv
from zenodo_hall_data import observable_transforms_in_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate constrained and unconstrained Hall GPs on a frozen holdout.")
    parser.add_argument("csv", help="completed-measurement CSV; no apparatus access or file mutation")
    parser.add_argument("--test-fraction", type=float, default=.25)
    parser.add_argument("--seed", type=int, default=20260921)
    parser.add_argument("--allow-processed-observable", action="store_true",
                        help="Required for figure-level transformed observables; output remains exploratory.")
    arguments = parser.parse_args()
    if not .05 <= arguments.test_fraction < .5:
        raise ValueError("test-fraction must be in [0.05, 0.5)")
    transforms = observable_transforms_in_csv(arguments.csv)
    if transforms and not arguments.allow_processed_observable:
        raise ValueError("CSV contains processed observables; pass --allow-processed-observable only for exploratory fitting")
    observations = load_observations_csv(arguments.csv)
    if len(observations) < 6:
        raise ValueError("at least six completed observations are required for a holdout")
    rng = np.random.default_rng(arguments.seed)
    indices = rng.permutation(len(observations))
    test_count = max(1, round(len(observations) * arguments.test_fraction))
    test_indices = set(indices[:test_count])
    train = [item for index, item in enumerate(observations) if index not in test_indices]
    test = [item for index, item in enumerate(observations) if index in test_indices]
    print(json.dumps({
        "warning": "Exploratory random holdout only. For a paper, freeze a physics-motivated holdout before model selection.",
        "train_points": len(train), "test_points": len(test), "seed": arguments.seed,
        "observable_transforms": sorted(transforms) or ["unspecified_or_raw"],
        "flux_odd_constrained": evaluate_holdout(train, test, enforce_flux_odd=True),
        "unconstrained_ablation": evaluate_holdout(train, test, enforce_flux_odd=False),
    }, indent=2))


if __name__ == "__main__":
    main()
