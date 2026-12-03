"""Create provenance-preserving canonical CSVs from Zenodo 7485725 figure data."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from zenodo_hall_data import read_fig3_experiment, read_fig4_experiment, write_canonical_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert released Fig. 3/4 Hall points without erasing provenance.")
    parser.add_argument("--source", type=Path, default=Path("data/zenodo_7485725"))
    parser.add_argument("--output", type=Path, default=Path("data/processed"))
    arguments = parser.parse_args(); arguments.output.mkdir(parents=True, exist_ok=True)
    fig3 = read_fig3_experiment(arguments.source / "Fig3" / "Fig3.csv")
    fig4 = read_fig4_experiment(arguments.source / "Fig4" / "Fig4.csv")
    write_canonical_csv(arguments.output / "zenodo_7485725_fig3_experiment.csv", fig3)
    write_canonical_csv(arguments.output / "zenodo_7485725_fig4_experiment.csv", fig4)
    print(json.dumps({"source": "Zenodo 7485725", "fig3_points": len(fig3), "fig4_points": len(fig4),
                      "warning": "Values are processed, rescaled time-averaged observables; not raw Delta_H or raw shots."}, indent=2))


if __name__ == "__main__":
    main()
