"""Validate active sampling on the released large-system DMRG Hall curves.

The released curve is a deterministic numerical reference.  A declared
synthetic observation error is added solely to emulate finite experimental
precision while comparing selection policies; it is not part of the Zenodo
dataset and is never presented as experimental noise.
"""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from hall_active_learning import FluxOddGaussianProcess, HallPoint, run_campaign
from dmrg_s10_oracle import InterpolatedDmrgExperiment, load_s10b_tube_average


def main() -> None:
    control, values = load_s10b_tube_average()
    candidates = [HallPoint(float(interaction), 1.15, .32*np.pi, 3.) for interaction in np.linspace(control.min(), control.max(), 81)]
    active = run_campaign(InterpolatedDmrgExperiment(control, values, seed=21), candidates, total_count=30, policy="active")
    random = run_campaign(InterpolatedDmrgExperiment(control, values, seed=21), candidates, total_count=30, policy="random")
    validation_u = np.linspace(control.min(), control.max(), 201)
    validation = [HallPoint(float(interaction), 1.15, .32*np.pi, 3.) for interaction in validation_u]
    truth = np.interp(validation_u, control, values)
    active_mean, active_variance = FluxOddGaussianProcess().fit(active).predict(validation)
    random_mean, _ = FluxOddGaussianProcess().fit(random).predict(validation)
    active_rmse, random_rmse = float(np.sqrt(np.mean((active_mean-truth)**2))), float(np.sqrt(np.mean((random_mean-truth)**2)))

    figure, axis = plt.subplots(figsize=(9, 5.6), dpi=120)
    axis.plot(control, values, "o", color="black", label="released DMRG tube-average points (25k)")
    axis.plot(validation_u, active_mean, color="#0072B2", label="plateau-oriented active GP")
    axis.fill_between(validation_u, active_mean-1.96*np.sqrt(active_variance), active_mean+1.96*np.sqrt(active_variance), color="#0072B2", alpha=.18)
    axis.plot(validation_u, random_mean, color="#D55E00", linestyle="--", label="random-scan GP")
    axis.set(xlabel="interaction U/t_x", ylabel="time-averaged Hall imbalance", title="Active learning on released large-system DMRG data")
    axis.grid(alpha=.3); axis.legend(); figure.tight_layout()
    results = Path("results"); results.mkdir(exist_ok=True); figure.savefig(results / "hall_dmrg_s10_active_learning.png"); plt.close(figure)
    summary = {"source": "Zenodo 7485725 Fig. S10B, tube average 25k", "dmrg_reference_points": len(control),
               "candidate_controls": len(candidates), "budget": len(active), "declared_synthetic_observation_error_at_100_shots": .05,
               "active_validation_rmse": active_rmse, "random_validation_rmse": random_rmse,
               "result": "active_advantage" if active_rmse < random_rmse else "no_active_advantage",
               "warning": "DMRG zero-temperature numerical reference plus injected planning noise; not experimental validation."}
    (results / "hall_dmrg_s10_active_learning_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
