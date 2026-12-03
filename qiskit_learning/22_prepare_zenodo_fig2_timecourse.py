"""Convert and visualize the released Fig. 2 quench time series."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from zenodo_hall_data import read_fig2_timecourse, write_timecourse_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare provenance-preserving Fig. 2 time-course data.")
    parser.add_argument("--source", type=Path, default=Path("data/zenodo_7485725/Fig2/Fig2.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/zenodo_7485725_fig2_timecourse.csv"))
    arguments = parser.parse_args(); arguments.output.parent.mkdir(parents=True, exist_ok=True)
    rows = read_fig2_timecourse(arguments.source); write_timecourse_csv(arguments.output, rows)
    usable = [item for item in rows if np.isfinite(item.scaled_hall_imbalance_error) and 1. <= item.time <= 5.]
    weights = np.asarray([1. / item.scaled_hall_imbalance_error**2 for item in usable])
    weighted_mean = float(np.average([item.scaled_hall_imbalance for item in usable], weights=weights))
    weighted_error = float(np.sqrt(1. / np.sum(weights)))

    figure, axes = plt.subplots(2, 1, figsize=(8.5, 7), dpi=120, sharex=True)
    time = np.asarray([item.time for item in rows])
    axes[0].errorbar(time, [item.current for item in rows], yerr=[item.current_error for item in rows], fmt="o-", label="J_x")
    axes[0].errorbar(time, [item.scaled_polarization for item in rows], yerr=[item.scaled_polarization_error for item in rows], fmt="o-", label="t_y_tilde/t_y P_y")
    axes[0].set(ylabel="published processed observables"); axes[0].grid(alpha=.3); axes[0].legend()
    valid = [item for item in rows if np.isfinite(item.scaled_hall_imbalance)]
    axes[1].errorbar([item.time for item in valid], [item.scaled_hall_imbalance for item in valid],
                     yerr=[item.scaled_hall_imbalance_error for item in valid], fmt="o-", color="#0072B2")
    axes[1].axhline(weighted_mean, color="#D55E00", linestyle="--", label="weighted mean, tau in [1,5]")
    axes[1].set(xlabel="quench time tau (hbar/t_x)", ylabel="scaled Hall imbalance"); axes[1].grid(alpha=.3); axes[1].legend()
    figure.suptitle("Zenodo Fig. 2 processed quench time course"); figure.tight_layout()
    results = Path("results"); results.mkdir(exist_ok=True); figure.savefig(results / "zenodo_fig2_timecourse.png"); plt.close(figure)
    print(json.dumps({"points": len(rows), "stationary_window_points": len(usable),
                      "weighted_scaled_hall_imbalance": weighted_mean, "weighted_standard_error": weighted_error,
                      "warning": "Published processed figure data; not raw P_y/J_x or individual shots."}, indent=2))


if __name__ == "__main__":
    main()
