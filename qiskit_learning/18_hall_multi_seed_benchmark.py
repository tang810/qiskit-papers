"""Multi-seed, budget-dependent synthetic benchmark for Hall active learning.

This estimates sample efficiency in the declared synthetic surrogate only. It
does not claim an experimental speed-up before the protocol's real-data phases.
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

from hall_active_learning import (FluxOddGaussianProcess, HallPoint, SyntheticHallExperiment,
                                  make_candidate_grid, run_campaign, synthetic_hall_mean)


def surface_rmse(model: FluxOddGaussianProcess, validation_points: list[HallPoint], truth: np.ndarray) -> float:
    prediction, _ = model.predict(validation_points)
    return float(np.sqrt(np.mean((prediction - truth)**2)))


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark Hall active learning across seeds and budgets.")
    parser.add_argument("--seeds", type=int, default=12)
    parser.add_argument("--max-budget", type=int, default=30)
    arguments = parser.parse_args()
    if arguments.seeds < 2:
        raise ValueError("at least two seeds are required to report a standard deviation")
    budgets = [budget for budget in (6, 10, 15, 20, 25, 30) if budget <= arguments.max_budget]
    if not budgets:
        raise ValueError("max-budget must be at least 6")

    candidates = make_candidate_grid(np.linspace(0., 8., 25), np.linspace(.8, 2.4, 9))
    validation_points = make_candidate_grid(np.linspace(0., 8., 31), np.linspace(.8, 2.4, 11))
    truth = np.asarray([synthetic_hall_mean(point, 1.2, .10) for point in validation_points])
    rows = []
    for seed in range(arguments.seeds):
        active = run_campaign(SyntheticHallExperiment(seed=1000 + seed), candidates,
                              total_count=max(budgets), policy="active", seed=seed)
        random = run_campaign(SyntheticHallExperiment(seed=1000 + seed), candidates,
                              total_count=max(budgets), policy="random", seed=seed)
        for budget in budgets:
            for policy, observations in (("active", active), ("random", random)):
                error = surface_rmse(FluxOddGaussianProcess().fit(observations[:budget]), validation_points, truth)
                rows.append((seed, budget, policy, error))

    results = Path("results"); results.mkdir(exist_ok=True)
    with (results / "hall_multi_seed_benchmark.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle); writer.writerow(["seed", "budget", "policy", "surface_rmse"]); writer.writerows(rows)
    figure, axis = plt.subplots(figsize=(8.5, 5.4), dpi=120)
    summary = {}
    for policy, colour in (("active", "#0072B2"), ("random", "#D55E00")):
        means, deviations = [], []
        for budget in budgets:
            values = np.asarray([row[3] for row in rows if row[1] == budget and row[2] == policy])
            means.append(float(np.mean(values))); deviations.append(float(np.std(values, ddof=1)))
        axis.plot(budgets, means, marker="o", color=colour, label=policy)
        axis.fill_between(budgets, np.asarray(means)-np.asarray(deviations), np.asarray(means)+np.asarray(deviations), color=colour, alpha=.18)
        summary[policy] = {str(budget): {"mean_rmse": means[i], "sample_std": deviations[i]} for i, budget in enumerate(budgets)}
    final_active = np.asarray([row[3] for row in rows if row[1] == budgets[-1] and row[2] == "active"])
    final_random = np.asarray([row[3] for row in rows if row[1] == budgets[-1] and row[2] == "random"])
    summary.update({"warning": "Synthetic-surrogate benchmark only; not evidence of experimental speed-up.",
                    "seeds": arguments.seeds, "active_win_rate_at_max_budget": float(np.mean(final_active < final_random))})
    axis.set(xlabel="measurement budget", ylabel="surface RMSE", title="Multi-seed synthetic Hall active-learning benchmark")
    axis.grid(alpha=.3); axis.legend(); figure.tight_layout(); figure.savefig(results / "hall_multi_seed_benchmark.png"); plt.close(figure)
    (results / "hall_multi_seed_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
