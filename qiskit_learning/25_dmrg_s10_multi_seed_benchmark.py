"""Multi-seed sample-efficiency benchmark on released large-system DMRG data."""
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
from hall_active_learning import FluxOddGaussianProcess, HallPoint, run_campaign


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-seed active-learning benchmark using Fig. S10B DMRG oracle.")
    parser.add_argument("--seeds", type=int, default=20)
    parser.add_argument("--tube-average", type=int, choices=(20, 25, 30), default=25,
                        help="released total-atom tube-distribution average in thousands")
    arguments = parser.parse_args()
    if arguments.seeds < 2:
        raise ValueError("at least two seeds are required")
    control, values = load_s10b_tube_average(total_atoms_thousands=arguments.tube_average)
    candidates = [HallPoint(float(u), 1.15, .32*np.pi, 3.) for u in np.linspace(control.min(), control.max(), 81)]
    validation_u = np.linspace(control.min(), control.max(), 201)
    validation = [HallPoint(float(u), 1.15, .32*np.pi, 3.) for u in validation_u]
    truth = np.interp(validation_u, control, values)
    budgets, rows = (6, 10, 15, 20, 25, 30), []
    for seed in range(arguments.seeds):
        active = run_campaign(InterpolatedDmrgExperiment(control, values, seed=1000+seed), candidates, total_count=max(budgets), policy="active", seed=seed)
        random = run_campaign(InterpolatedDmrgExperiment(control, values, seed=1000+seed), candidates, total_count=max(budgets), policy="random", seed=seed)
        for budget in budgets:
            for policy, observations in (("active", active), ("random", random)):
                mean, _ = FluxOddGaussianProcess().fit(observations[:budget]).predict(validation)
                rows.append((seed, budget, policy, float(np.sqrt(np.mean((mean-truth)**2)))))

    results = Path("results"); results.mkdir(exist_ok=True)
    stem = "hall_dmrg_s10_multi_seed" if arguments.tube_average == 25 else f"hall_dmrg_s10_{arguments.tube_average}k_multi_seed"
    with (results / f"{stem}.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle); writer.writerow(["seed", "budget", "policy", "validation_rmse"]); writer.writerows(rows)
    figure, axis = plt.subplots(figsize=(8.5, 5.4), dpi=120); summary = {}
    for policy, colour in (("active", "#0072B2"), ("random", "#D55E00")):
        means, deviations = [], []
        for budget in budgets:
            sample = np.asarray([row[3] for row in rows if row[1] == budget and row[2] == policy])
            means.append(float(sample.mean())); deviations.append(float(sample.std(ddof=1)))
        axis.plot(budgets, means, marker="o", color=colour, label=policy)
        axis.fill_between(budgets, np.asarray(means)-np.asarray(deviations), np.asarray(means)+np.asarray(deviations), color=colour, alpha=.18)
        summary[policy] = {str(budget): {"mean_rmse": means[i], "sample_std": deviations[i]} for i, budget in enumerate(budgets)}
    final_active = np.asarray([row[3] for row in rows if row[1] == 30 and row[2] == "active"])
    final_random = np.asarray([row[3] for row in rows if row[1] == 30 and row[2] == "random"])
    summary.update({"source": f"Zenodo 7485725 Fig. S10B, zero-temperature DMRG tube average {arguments.tube_average}k",
                    "seeds": arguments.seeds, "active_win_rate_at_30": float(np.mean(final_active < final_random)),
                    "warning": "DMRG numerical reference plus injected planning noise; not experimental validation."})
    axis.set(xlabel="measurement budget", ylabel="DMRG-validation RMSE", title="Multi-seed active learning on released DMRG curve")
    axis.grid(alpha=.3); axis.legend(); figure.tight_layout(); figure.savefig(results / f"{stem}.png"); plt.close(figure)
    (results / f"{stem}_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
