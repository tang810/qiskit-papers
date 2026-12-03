"""Compare policies under declared synthetic cost, failure and drift assumptions."""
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
    parser = argparse.ArgumentParser(description="Synthetic prospective cost benchmark; never experimental evidence.")
    parser.add_argument("--seeds", type=int, default=20); parser.add_argument("--accepted-budget", type=int, default=30)
    parser.add_argument("--failure-probability", type=float, default=.06); parser.add_argument("--drift-amplitude", type=float, default=.025)
    parser.add_argument("--base-duration-minutes", type=float, default=8.); parser.add_argument("--shots", type=int, default=500)
    parser.add_argument("--target-rmse", type=float, default=.03,
                        help="predeclared DMRG-validation RMSE target for synthetic time-to-precision comparison")
    args = parser.parse_args()
    control, values = load_s10b_tube_average(); candidates = [HallPoint(float(u), 1.15, .32*np.pi, 3.) for u in np.linspace(control.min(), control.max(), 81)]
    grid_u = np.linspace(control.min(), control.max(), 201); grid = [HallPoint(float(u), 1.15, .32*np.pi, 3.) for u in grid_u]; truth = np.interp(grid_u, control, values)
    if args.target_rmse <= 0:
        raise ValueError("target RMSE must be positive")
    rows = []
    for seed in range(args.seeds):
        for policy in ("active", "variance", "hybrid", "random"):
            oracle = InterpolatedDmrgExperiment(control, values, seed=1000 + seed)
            experiment = SyntheticProspectiveExperiment(oracle, seed=seed, failure_probability=args.failure_probability,
                                                        drift_amplitude=args.drift_amplitude, base_duration_minutes=args.base_duration_minutes, shots=args.shots)
            observations, records = run_synthetic_prospective_campaign(experiment, candidates, accepted_budget=args.accepted_budget, policy=policy, seed=seed)
            prediction, _ = FluxOddGaussianProcess().fit(observations).predict(grid)
            final_rmse = float(np.sqrt(np.mean((prediction-truth)**2)))
            accepted_seen = 0; time_to_target = float("nan"); successful_to_target = float("nan")
            for index, record in enumerate(records):
                if record.quality_flag != "accepted":
                    continue
                accepted_seen += 1
                if accepted_seen < 6:
                    continue
                prefix_prediction, _ = FluxOddGaussianProcess().fit(observations[:accepted_seen]).predict(grid)
                prefix_rmse = float(np.sqrt(np.mean((prefix_prediction-truth)**2)))
                if prefix_rmse <= args.target_rmse:
                    time_to_target = float(sum(item.duration_minutes for item in records[:index+1]))
                    successful_to_target = float(accepted_seen)
                    break
            rows.append((seed, policy, len(records), sum(record.duration_minutes for record in records),
                         sum(record.quality_flag == "rejected" for record in records), final_rmse, successful_to_target, time_to_target))
    results = Path("results"); results.mkdir(exist_ok=True)
    with (results / "hall_synthetic_prospective_cost_benchmark.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle); writer.writerow(["seed", "policy", "attempts", "total_duration_minutes", "rejected_attempts", "validation_rmse", "successful_measurements_to_target", "minutes_to_target"]); writer.writerows(rows)
    summary = {"source": "Zenodo 7485725 Fig. S10B DMRG + declared synthetic operations model", "seeds": args.seeds,
               "accepted_budget": args.accepted_budget, "target_rmse": args.target_rmse, "assumptions": {"failure_probability": args.failure_probability, "drift_amplitude": args.drift_amplitude, "base_duration_minutes": args.base_duration_minutes, "shots": args.shots},
               "warning": "All run records, failures, duration and drift are synthetic; not experimental validation."}
    figure, axes = plt.subplots(1, 2, figsize=(10, 4.5), dpi=120)
    for policy, colour in (("active", "#0072B2"), ("variance", "#009E73"), ("hybrid", "#CC79A7"), ("random", "#D55E00")):
        subset = [row for row in rows if row[1] == policy]
        duration, rmse = np.asarray([row[3] for row in subset]), np.asarray([row[5] for row in subset])
        target_times = np.asarray([row[7] for row in subset], dtype=float); target_successes = np.asarray([row[6] for row in subset], dtype=float)
        summary[policy] = {"mean_duration_minutes_at_full_budget": float(duration.mean()), "mean_rmse_at_full_budget": float(rmse.mean()), "sample_std_rmse": float(rmse.std(ddof=1)), "mean_rejected_attempts": float(np.mean([row[4] for row in subset])),
                           "target_reached_rate": float(np.mean(np.isfinite(target_times))), "mean_minutes_to_target": float(np.nanmean(target_times)) if np.any(np.isfinite(target_times)) else float("nan"),
                           "mean_successful_measurements_to_target": float(np.nanmean(target_successes)) if np.any(np.isfinite(target_successes)) else float("nan")}
        axes[0].scatter(duration, rmse, color=colour, alpha=.7, label=policy); axes[1].bar(policy, np.nanmean(target_times), color=colour)
    axes[0].set(xlabel="synthetic elapsed minutes at full budget", ylabel="DMRG validation RMSE", title="Cost/accuracy under declared assumptions"); axes[0].legend(); axes[0].grid(alpha=.25)
    axes[1].set(ylabel="mean synthetic minutes to target RMSE", title=f"Time to RMSE ≤ {args.target_rmse:g}"); figure.tight_layout(); figure.savefig(results / "hall_synthetic_prospective_cost_benchmark.png"); plt.close(figure)
    (results / "hall_synthetic_prospective_cost_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
