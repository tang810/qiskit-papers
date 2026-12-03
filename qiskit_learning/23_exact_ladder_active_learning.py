"""Run active learning against a finite-system exact-ladder quench oracle."""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from hall_active_learning import FluxOddGaussianProcess, HallPoint, make_candidate_grid, run_campaign
from hall_ladder_exact import ExactLadder, NoisyExactLadderExperiment


def main() -> None:
    ladder = ExactLadder()
    raw_candidates = make_candidate_grid(np.linspace(0., 12., 13), np.linspace(.8, 2.4, 5), times=np.arange(1., 6.))
    instrument = NoisyExactLadderExperiment(ladder, seed=111)
    candidates = [point for point in raw_candidates if instrument.is_stable(point)]
    active = run_campaign(NoisyExactLadderExperiment(ladder, seed=111), candidates, total_count=30, policy="active")
    variance = run_campaign(NoisyExactLadderExperiment(ladder, seed=111), candidates, total_count=30, policy="variance")
    random = run_campaign(NoisyExactLadderExperiment(ladder, seed=111), candidates, total_count=30, policy="random")

    # A held-out physical slice is intentionally not used to train either GP.
    interactions = np.linspace(0., 12., 61)
    all_slice = [HallPoint(float(u), 1.2, .32*np.pi, 2.) for u in interactions]
    slice_points = [point for point in all_slice if instrument.is_stable(point)]
    truth = np.asarray([ladder.observables_after_quench(point, time=point.time)[2] for point in slice_points])
    active_mean, active_variance = FluxOddGaussianProcess().fit(active).predict(slice_points)
    variance_mean, _ = FluxOddGaussianProcess().fit(variance).predict(slice_points)
    random_mean, _ = FluxOddGaussianProcess().fit(random).predict(slice_points)
    active_rmse = float(np.sqrt(np.mean((active_mean-truth)**2)))
    variance_rmse = float(np.sqrt(np.mean((variance_mean-truth)**2)))
    random_rmse = float(np.sqrt(np.mean((random_mean-truth)**2)))

    figure, axis = plt.subplots(figsize=(9, 5.6), dpi=120)
    values = np.asarray([point.interaction for point in slice_points])
    axis.plot(values, truth, color="black", linewidth=2, label="finite-system ED truth (held out)")
    axis.plot(values, active_mean, color="#0072B2", label="active GP")
    axis.fill_between(values, active_mean-1.96*np.sqrt(active_variance), active_mean+1.96*np.sqrt(active_variance),
                      color="#0072B2", alpha=.18)
    axis.plot(values, random_mean, color="#D55E00", linestyle="--", label="random-scan GP")
    axis.plot(values, variance_mean, color="#009E73", linestyle=":", label="variance-only active GP")
    axis.set(xlabel="interaction U/t_x", ylabel="Hall imbalance D_H", title="Active learning on a finite exact ladder")
    axis.grid(alpha=.3); axis.legend(); figure.tight_layout()
    results = Path("results"); results.mkdir(exist_ok=True); figure.savefig(results / "hall_exact_ladder_active_learning.png"); plt.close(figure)
    summary = {"candidate_controls_before_current_filter": len(raw_candidates), "stable_candidates": len(candidates),
               "budget": len(active), "active_held_out_slice_rmse": active_rmse,
               "variance_only_held_out_slice_rmse": variance_rmse,
               "random_held_out_slice_rmse": random_rmse,
               "result": "no_plateau_active_advantage" if active_rmse >= random_rmse else "plateau_active_advantage",
               "interpretation": "The plateau-oriented acquisition prior is mismatched to this finite three-rung ED system; do not claim a speed-up from this run.",
               "warning": "Finite three-rung ED reference only; not a thermodynamic-limit or experimental claim."}
    (results / "hall_exact_ladder_active_learning_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
