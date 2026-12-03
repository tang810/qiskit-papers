"""Evaluate a content-verified frozen Hall holdout manifest."""
from __future__ import annotations
import argparse
import json
from hall_holdout import evaluate_frozen_holdout
from zenodo_hall_data import observable_transforms_in_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate a frozen Hall holdout after verifying its input hash.")
    parser.add_argument("csv"); parser.add_argument("manifest")
    parser.add_argument("--allow-processed-observable", action="store_true")
    args = parser.parse_args()
    if observable_transforms_in_csv(args.csv) and not args.allow_processed_observable:
        raise ValueError("processed observable detected; explicitly acknowledge with --allow-processed-observable")
    print(json.dumps(evaluate_frozen_holdout(args.csv, args.manifest), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
