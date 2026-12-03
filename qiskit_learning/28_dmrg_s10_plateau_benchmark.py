"""Assess how quickly policies localize a declared DMRG plateau onset.

The endpoint is the first U at which the curve reaches 90% of a *declared
finite-window tail median*.  It is intentionally not labelled an experimental
or infinite-U universal threshold: Fig. S10B is a processed zero-temperature
DMRG reference curve. Active, random, and equal-budget uniform scans are
compared; the public curve is never presented as new experimental data.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from dmrg_s10_oracle import InterpolatedDmrgExperiment, load_s10b_tube_average
from hall_active_learning import (FluxOddGaussianProcess, HallPoint, finite_window_plateau_reference,
                                  plateau_onset, posterior_plateau_onsets, run_campaign)


def _quantiles(values: np.ndarray) -> tuple[float, float]:
    finite = values[np.isfinite(values)]
    return ((float(np.quantile(finite, .025)), float(np.quantile(finite, .975))) if finite.size else (float("nan"), float("nan")))


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-seed plateau-onset benchmark on released Fig. S10B DMRG data.")
    parser.add_argument("--seeds", type=int, default=20)
    parser.add_argument("--tube-average", type=int, choices=(20, 25, 30), default=25)
    parser.add_argument("--posterior-samples", type=int, default=400)
    parser.add_argument("--hybrid-switch-count", type=int, default=15,
                        help="fixed number of total observations before plateau-oriented sampling switches to variance sampling")
    args = parser.parse_args()
    if args.seeds < 2:
        raise ValueError("at least two seeds are required")
    control, values = load_s10b_tube_average(total_atoms_thousands=args.tube_average)
    validation_u = np.linspace(control.min(), control.max(), 201)
    validation = [HallPoint(float(u), 1.15, .32*np.pi, 3.) for u in validation_u]
    truth = np.interp(validation_u, control, values)
    reference = finite_window_plateau_reference(truth)
    true_onset = plateau_onset(validation_u, truth, reference)
    candidates = [HallPoint(float(u), 1.15, .32*np.pi, 3.) for u in np.linspace(control.min(), control.max(), 81)]
    budgets, rows = (10, 15, 20, 25, 30), []
    for seed in range(args.seeds):
        campaigns = {
            policy: run_campaign(InterpolatedDmrgExperiment(control, values, seed=1000 + seed), candidates,
                                 total_count=max(budgets), policy=policy, seed=seed,
                                 hybrid_switch_count=args.hybrid_switch_count)
            for policy in ("active", "variance", "hybrid", "random", "uniform")
        }
        for budget in budgets:
            for policy, observations in campaigns.items():
                model = FluxOddGaussianProcess().fit(observations[:budget])
                mean, _ = model.predict(validation)
                estimate = plateau_onset(validation_u, mean, reference)
                draws = posterior_plateau_onsets(model, validation, plateau_reference=reference,
                                                  samples=args.posterior_samples, seed=seed * 100 + budget)
                lower, upper = _quantiles(draws)
                rows.append((seed, budget, policy, estimate, abs(estimate - true_onset) if np.isfinite(estimate) else float("nan"),
                             lower, upper, float(np.mean(~np.isfinite(draws)))))
    results = Path("results"); results.mkdir(exist_ok=True)
    stem = "hall_dmrg_s10_plateau" if args.tube_average == 25 else f"hall_dmrg_s10_{args.tube_average}k_plateau"
    with (results / f"{stem}.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["seed", "budget", "policy", "estimated_onset", "absolute_onset_error", "posterior_lower_95", "posterior_upper_95", "posterior_no_onset_fraction"])
        writer.writerows(rows)
    summary: dict[str, object] = {"source": f"Zenodo 7485725 Fig. S10B, zero-temperature DMRG tube average {args.tube_average}k",
                                  "endpoint": "first U reaching 90% of finite-window tail-median reference",
                                  "density_interpretation": "n=1 normalized planning slice; released curve does not identify a density axis",
                                  "uniform_baseline": "equal-spaced candidate controls at the same measurement budget",
                                  "tail_median_reference": reference, "true_onset_on_201_point_grid": true_onset,
                                  "seeds": args.seeds, "posterior_samples_per_fit": args.posterior_samples,
                                  "warning": "DMRG numerical reference plus injected planning noise; not experimental validation."}
    for policy in ("active", "variance", "hybrid", "random", "uniform"):
        per_budget = {}
        for budget in budgets:
            selected = [row for row in rows if row[1] == budget and row[2] == policy]
            error = np.asarray([row[4] for row in selected], dtype=float)
            per_budget[str(budget)] = {"mean_absolute_onset_error": float(np.nanmean(error)),
                                       "sample_std": float(np.nanstd(error, ddof=1)),
                                       "finite_estimate_rate": float(np.mean(np.isfinite(error))),
                                       "mean_posterior_no_onset_fraction": float(np.mean([row[7] for row in selected]))}
        summary[policy] = per_budget
    for policy in ("active", "variance", "hybrid", "random"):
        policy_30 = np.asarray([row[4] for row in rows if row[1] == 30 and row[2] == policy])
        uniform_30 = np.asarray([row[4] for row in rows if row[1] == 30 and row[2] == "uniform"])
        summary[f"{policy}_win_rate_vs_uniform_at_30"] = float(np.mean(policy_30 < uniform_30))
    summary["hybrid_switch_count"] = args.hybrid_switch_count
    (results / f"{stem}_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
