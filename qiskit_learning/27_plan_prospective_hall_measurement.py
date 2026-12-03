"""Create a human-review measurement plan from provenance-validated data.

It has no device-control code.  A lab operator must still approve the written
plan against current interlocks, safe envelopes and calibration status.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from hall_active_learning import FluxOddGaussianProcess, choose_information_point, load_observations_csv, make_candidate_grid
from hall_experiment_io import validate_measurement_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Make a human-review Hall measurement plan from strict-QC data.")
    parser.add_argument("csv", help="strict prospective measurement-summary CSV")
    parser.add_argument("--output", default="results/next_prospective_hall_plan.json")
    parser.add_argument("--u-min", type=float, default=0.0); parser.add_argument("--u-max", type=float, default=8.0)
    parser.add_argument("--u-points", type=int, default=25)
    parser.add_argument("--ty-min", type=float, default=0.8); parser.add_argument("--ty-max", type=float, default=2.4)
    parser.add_argument("--ty-points", type=int, default=9)
    parser.add_argument("--flux", type=float, default=.32 * np.pi)
    parser.add_argument("--time-min", type=float, default=1.0); parser.add_argument("--time-max", type=float, default=5.0)
    parser.add_argument("--time-points", type=int, default=9)
    parser.add_argument("--density-min", type=float, default=.8); parser.add_argument("--density-max", type=float, default=1.2)
    parser.add_argument("--density-points", type=int, default=5)
    args = parser.parse_args()

    if (args.u_min < 0 or args.u_max < args.u_min or args.ty_min <= 0 or args.ty_max < args.ty_min
            or args.time_min < 0 or args.time_max < args.time_min or args.density_min <= 0 or args.density_max < args.density_min):
        raise ValueError("invalid candidate safety envelope")
    report = validate_measurement_csv(args.csv, strict_prospective=True)
    if not report.passed:
        raise ValueError("strict prospective quality gate failed; inspect a QC report before planning")
    observations = load_observations_csv(args.csv)
    candidates = make_candidate_grid(np.linspace(args.u_min, args.u_max, args.u_points),
                                     np.linspace(args.ty_min, args.ty_max, args.ty_points), args.flux,
                                     np.linspace(args.time_min, args.time_max, args.time_points),
                                     np.linspace(args.density_min, args.density_max, args.density_points))
    model = FluxOddGaussianProcess().fit(observations)
    point = choose_information_point(model, candidates, {item.point for item in observations})
    mean, variance = model.predict([point])
    plan = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_sha256": report.sha256,
        "input_rows": report.total_rows,
        "next_control": {"interaction_U_over_tx": point.interaction, "synthetic_tunnelling_ty_over_tx": point.synthetic_tunnelling,
                         "normalized_density_n": point.density, "flux_radians": point.flux, "time_tau_hbar_over_tx": point.time},
        "predicted_hall_imbalance": float(mean[0]), "posterior_standard_deviation": float(np.sqrt(variance[0])),
        "candidate_envelope": {"interaction": [args.u_min, args.u_max], "synthetic_tunnelling": [args.ty_min, args.ty_max], "density": [args.density_min, args.density_max], "time": [args.time_min, args.time_max], "flux": args.flux},
        "execution_authority": "none",
        "required_human_review": ["confirm current apparatus safe envelope and interlocks", "confirm calibration_id remains valid", "approve shot count and raw-data destination", "record acceptance or rejection with reason"],
    }
    destination = Path(args.output); destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(plan, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
