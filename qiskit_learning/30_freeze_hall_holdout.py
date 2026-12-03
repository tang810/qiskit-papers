"""Freeze a physics-defined Hall-response holdout before model selection."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from hall_holdout import freeze_interaction_window_holdout
from zenodo_hall_data import observable_transforms_in_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Freeze an interaction-window Hall holdout manifest.")
    parser.add_argument("csv"); parser.add_argument("--u-min", type=float, required=True); parser.add_argument("--u-max", type=float, required=True)
    parser.add_argument("--output", default="results/frozen_hall_holdout.json")
    parser.add_argument("--allow-processed-observable", action="store_true",
                        help="required only for exploratory figure-level data; never converts it into raw D_H.")
    args = parser.parse_args()
    if observable_transforms_in_csv(args.csv) and not args.allow_processed_observable:
        raise ValueError("processed observable detected; explicitly acknowledge with --allow-processed-observable")
    manifest = freeze_interaction_window_holdout(args.csv, args.u_min, args.u_max)
    output = Path(args.output); output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
