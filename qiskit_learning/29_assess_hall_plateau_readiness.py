"""Assess a predeclared plateau-calibration stopping rule from strict-QC data.

This program neither executes a run nor grants permission to stop a campaign;
it produces evidence for a scientist's decision using a rule selected before
looking at the current posterior.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np

from hall_active_learning import (FluxOddGaussianProcess, HallPoint, posterior_plateau_onsets,
                                  summarize_plateau_onsets, universal_hall_imbalance)
from hall_experiment_io import validate_measurement_csv
from hall_active_learning import load_observations_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Assess a declared Hall-plateau stopping criterion from strict-QC data.")
    parser.add_argument("csv", help="strict prospective measurement-summary CSV")
    reference = parser.add_mutually_exclusive_group(required=True)
    reference.add_argument("--plateau-reference", type=float, help="predeclared reference in the exact observable convention of the CSV")
    reference.add_argument("--use-analytic-reference", action="store_true",
                           help="use 2/t_y*tan(phi/2); valid only for a common raw-D_H t_y/flux slice")
    parser.add_argument("--u-min", type=float, required=True); parser.add_argument("--u-max", type=float, required=True)
    parser.add_argument("--u-points", type=int, default=201); parser.add_argument("--fraction", type=float, default=.9)
    parser.add_argument("--posterior-samples", type=int, default=1000); parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--max-interval-width", type=float, required=True,
                        help="predeclared maximum 95%% onset-interval width in U/t_x")
    parser.add_argument("--max-no-onset-fraction", type=float, default=.05)
    parser.add_argument("--output", default="results/hall_plateau_readiness.json")
    args = parser.parse_args()
    if args.u_min < 0 or args.u_max <= args.u_min or args.u_points < 3 or not 0 < args.fraction < 1:
        raise ValueError("invalid interaction grid or plateau fraction")
    if args.max_interval_width <= 0 or not 0 <= args.max_no_onset_fraction <= 1:
        raise ValueError("invalid stopping thresholds")
    qc = validate_measurement_csv(args.csv, strict_prospective=True)
    if not qc.passed:
        raise ValueError("strict prospective quality gate failed")
    observations = load_observations_csv(args.csv)
    if args.use_analytic_reference:
        controls = {(item.point.synthetic_tunnelling, item.point.flux) for item in observations}
        if len(controls) != 1:
            raise ValueError("analytic reference requires one common t_y/flux slice")
        plateau_reference = universal_hall_imbalance(observations[0].point)
        reference_kind = "analytic_raw_D_H"
    else:
        if args.plateau_reference == 0:
            raise ValueError("plateau reference must be nonzero")
        plateau_reference, reference_kind = args.plateau_reference, "user_predeclared"
    grid = [HallPoint(float(u), observations[0].point.synthetic_tunnelling, observations[0].point.flux, observations[0].point.time)
            for u in np.linspace(args.u_min, args.u_max, args.u_points)]
    model = FluxOddGaussianProcess().fit(observations)
    draws = posterior_plateau_onsets(model, grid, plateau_reference=plateau_reference,
                                     fraction=args.fraction, samples=args.posterior_samples, seed=args.seed)
    summary = summarize_plateau_onsets(draws)
    eligible = summary["interval_width_95"] <= args.max_interval_width and summary["no_onset_fraction"] <= args.max_no_onset_fraction
    result = {"input_sha256": qc.sha256, "completed_observations": len(observations), "reference_kind": reference_kind,
              "plateau_reference": plateau_reference, "fraction": args.fraction, "onset_posterior": summary,
              "predeclared_stopping_thresholds": {"max_interval_width": args.max_interval_width, "max_no_onset_fraction": args.max_no_onset_fraction},
              "eligible_for_human_stop_review": eligible,
              "warning": "Eligibility is a statistical criterion only. A scientist must review apparatus stability, calibration validity and prospective holdout requirements; no hardware is controlled."}
    output = Path(args.output); output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
