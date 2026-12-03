"""Sensitivity analysis for the declared synthetic prospective cost model.

It varies assumptions rather than treating a single invented failure/drift
setting as evidence.  All output remains synthetic.
"""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from dmrg_s10_oracle import InterpolatedDmrgExperiment, load_s10b_tube_average
from hall_active_learning import FluxOddGaussianProcess, HallPoint
from prospective_simulator import SyntheticProspectiveExperiment, run_synthetic_prospective_campaign


def main() -> None:
    parser = argparse.ArgumentParser(description="Sensitivity scan of explicitly synthetic operations assumptions.")
    parser.add_argument("--seeds", type=int, default=10); parser.add_argument("--accepted-budget", type=int, default=30)
    parser.add_argument("--target-rmse", type=float, default=.03); args = parser.parse_args()
    if args.seeds < 2 or args.target_rmse <= 0:
        raise ValueError("need at least two seeds and a positive target RMSE")
    control, values = load_s10b_tube_average(); candidates = [HallPoint(float(u), 1.15, .32*np.pi, 3.) for u in np.linspace(control.min(), control.max(), 81)]
    grid_u = np.linspace(control.min(), control.max(), 201); grid = [HallPoint(float(u), 1.15, .32*np.pi, 3.) for u in grid_u]; truth = np.interp(grid_u, control, values)
    rows = []
    for failure_probability in (0., .06, .15):
        for drift_amplitude in (0., .025, .06):
            for seed in range(args.seeds):
                for policy in ("active", "variance", "hybrid", "random"):
                    experiment = SyntheticProspectiveExperiment(InterpolatedDmrgExperiment(control, values, seed=1000+seed), seed=seed,
                                                                failure_probability=failure_probability, drift_amplitude=drift_amplitude)
                    observations, records = run_synthetic_prospective_campaign(experiment, candidates, accepted_budget=args.accepted_budget, policy=policy, seed=seed)
                    target_time = float("nan"); accepted_seen = 0
                    for index, record in enumerate(records):
                        if record.quality_flag != "accepted": continue
                        accepted_seen += 1
                        if accepted_seen >= 6:
                            prediction, _ = FluxOddGaussianProcess().fit(observations[:accepted_seen]).predict(grid)
                            if np.sqrt(np.mean((prediction-truth)**2)) <= args.target_rmse:
                                target_time = sum(item.duration_minutes for item in records[:index+1]); break
                    rows.append((failure_probability, drift_amplitude, seed, policy, target_time))
    results = Path("results"); results.mkdir(exist_ok=True)
    with (results / "hall_synthetic_cost_sensitivity.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle); writer.writerow(["failure_probability", "drift_amplitude", "seed", "policy", "minutes_to_target"]); writer.writerows(rows)
    summary = {"source": "Zenodo 7485725 Fig. S10B DMRG + synthetic operations-model sensitivity scan", "seeds": args.seeds,
               "target_rmse": args.target_rmse, "failure_probabilities": [0., .06, .15], "drift_amplitudes": [0., .025, .06],
               "warning": "Failure, drift and elapsed time are synthetic assumptions, not laboratory observations.", "conditions": {}}
    figure, axis = plt.subplots(figsize=(9, 5.4), dpi=120)
    for policy, colour in (("active", "#0072B2"), ("variance", "#009E73"), ("hybrid", "#CC79A7"), ("random", "#D55E00")):
        means = []
        for failure_probability in (0., .06, .15):
            for drift_amplitude in (0., .025, .06):
                sample = np.asarray([row[4] for row in rows if row[0] == failure_probability and row[1] == drift_amplitude and row[3] == policy], dtype=float)
                key = f"failure_{failure_probability:g}_drift_{drift_amplitude:g}"
                entry = summary["conditions"].setdefault(key, {})
                entry[policy] = {"target_reached_rate": float(np.mean(np.isfinite(sample))), "mean_minutes_to_target": float(np.nanmean(sample)) if np.any(np.isfinite(sample)) else float("nan")}
                means.append(entry[policy]["mean_minutes_to_target"])
        axis.plot(range(9), means, marker="o", label=policy, color=colour)
    axis.set(xlabel="assumption condition: failure 0/.06/.15 × drift 0/.025/.06", ylabel="synthetic minutes to target", title=f"Sensitivity: time to RMSE ≤ {args.target_rmse:g}")
    axis.set_xticks(range(9), [f"f{f:g}\nd{d:g}" for f in (0., .06, .15) for d in (0., .025, .06)]); axis.legend(); axis.grid(alpha=.25); figure.tight_layout(); figure.savefig(results / "hall_synthetic_cost_sensitivity.png"); plt.close(figure)
    (results / "hall_synthetic_cost_sensitivity_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
