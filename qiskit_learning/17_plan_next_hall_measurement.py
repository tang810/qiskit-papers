"""Fit completed Hall measurements and propose one *next* measurement point.

This program never controls laboratory equipment.  It writes a recommendation
for human review, including its predicted response and posterior uncertainty.
"""
from __future__ import annotations

import argparse
import json
import numpy as np

from hall_active_learning import (FluxOddGaussianProcess, choose_information_point,
                                  load_observations_csv, make_candidate_grid)
from zenodo_hall_data import observable_transforms_in_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Plan one Hall-response measurement from completed CSV data.")
    parser.add_argument("csv", help="completed-measurement CSV; see README for required columns")
    parser.add_argument("--u-min", type=float, default=0.0)
    parser.add_argument("--u-max", type=float, default=8.0)
    parser.add_argument("--u-points", type=int, default=25)
    parser.add_argument("--ty-min", type=float, default=0.8)
    parser.add_argument("--ty-max", type=float, default=2.4)
    parser.add_argument("--ty-points", type=int, default=9)
    parser.add_argument("--flux", type=float, default=0.32 * np.pi)
    parser.add_argument("--time-min", type=float, default=1.0, help="minimum quench observation time tau")
    parser.add_argument("--time-max", type=float, default=5.0, help="maximum quench observation time tau")
    parser.add_argument("--time-points", type=int, default=9)
    parser.add_argument("--no-flux-symmetry", action="store_true",
                        help="Ablation only: disable the D_H(phi)=-D_H(-phi) physics constraint.")
    parser.add_argument("--allow-processed-observable", action="store_true",
                        help="Required for non-raw figure-level data; does not make it valid for raw-D_H plateau claims.")
    arguments = parser.parse_args()

    transforms = observable_transforms_in_csv(arguments.csv)
    if transforms and not arguments.allow_processed_observable:
        raise ValueError("CSV contains processed observables; pass --allow-processed-observable only for exploratory fitting")
    observations = load_observations_csv(arguments.csv)
    candidates = make_candidate_grid(np.linspace(arguments.u_min, arguments.u_max, arguments.u_points),
                                     np.linspace(arguments.ty_min, arguments.ty_max, arguments.ty_points),
                                     arguments.flux,
                                     np.linspace(arguments.time_min, arguments.time_max, arguments.time_points))
    model = FluxOddGaussianProcess(enforce_flux_odd=not arguments.no_flux_symmetry).fit(observations)
    proposed = choose_information_point(model, candidates, {item.point for item in observations})
    mean, variance = model.predict([proposed])
    print(json.dumps({
        "warning": "Planning recommendation only; approve bounds, apparatus safety, and calibration before execution.",
        "completed_observations": len(observations),
        "flux_odd_constraint": not arguments.no_flux_symmetry,
        "observable_transforms": sorted(transforms) or ["unspecified_or_raw"],
        "next_control": {"interaction_U_over_tx": proposed.interaction,
                         "synthetic_tunnelling_ty_over_tx": proposed.synthetic_tunnelling,
                         "flux_radians": proposed.flux, "time_tau_hbar_over_tx": proposed.time},
        "predicted_hall_imbalance": float(mean[0]),
        "posterior_standard_deviation": float(np.sqrt(variance[0])),
    }, indent=2))


if __name__ == "__main__":
    main()
