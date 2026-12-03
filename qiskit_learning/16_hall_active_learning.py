"""Run a reproducible synthetic benchmark for Hall-response active learning."""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from hall_active_learning import (FluxOddGaussianProcess, HallPoint, SyntheticHallExperiment,
                                  make_candidate_grid, plateau_onset, run_campaign,
                                  synthetic_hall_mean, universal_hall_imbalance)

RESULTS = Path("results")


def save_campaign_csv(path: Path, observations) -> None:
    lines = ["step,interaction,synthetic_tunnelling,flux,time,hall_imbalance,standard_error,shots"]
    for step, item in enumerate(observations, 1):
        lines.append(f"{step},{item.point.interaction:.8f},{item.point.synthetic_tunnelling:.8f},"
                     f"{item.point.flux:.8f},{item.point.time:.8f},{item.hall_imbalance:.8f},"
                     f"{item.standard_error:.8f},{item.shots}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    interactions, tunnelings = np.linspace(0., 12., 37), np.linspace(.8, 2.4, 9)
    candidates = make_candidate_grid(interactions, tunnelings)
    # Independent identically seeded instruments make the policy comparison fair.
    active = run_campaign(SyntheticHallExperiment(seed=12), candidates, policy="active")
    random = run_campaign(SyntheticHallExperiment(seed=12), candidates, policy="random")
    save_campaign_csv(RESULTS / "hall_active_campaign.csv", active)
    save_campaign_csv(RESULTS / "hall_random_campaign.csv", random)

    active_model, random_model = FluxOddGaussianProcess().fit(active), FluxOddGaussianProcess().fit(random)
    unconstrained_model = FluxOddGaussianProcess(enforce_flux_odd=False).fit(active)
    slice_points = [HallPoint(float(u), 1.2, .32*np.pi) for u in interactions]
    truth = np.asarray([synthetic_hall_mean(point, 1.2, .10) for point in slice_points])
    active_mean, active_var = active_model.predict(slice_points)
    random_mean, _ = random_model.predict(slice_points)
    universal = universal_hall_imbalance(slice_points[0])

    figure, axis = plt.subplots(figsize=(9, 5.6), dpi=120)
    axis.plot(interactions, truth, color="black", linewidth=2, label="synthetic ground truth (hidden from learner)")
    axis.plot(interactions, active_mean, color="#0072B2", label="physics-aware active GP")
    axis.fill_between(interactions, active_mean-1.96*np.sqrt(active_var), active_mean+1.96*np.sqrt(active_var),
                      color="#0072B2", alpha=.18)
    axis.plot(interactions, random_mean, color="#D55E00", linestyle="--", label="random-scan GP")
    axis.axhline(.9*universal, color="#666666", linestyle=":", label="90% plateau criterion")
    axis.set(xlabel="interaction U / t_x", ylabel="Hall imbalance D_H", title="Active learning of a Hall-response crossover")
    axis.grid(alpha=.3); axis.legend(fontsize=8); figure.tight_layout()
    figure.savefig(RESULTS / "hall_active_learning_slice.png"); plt.close(figure)

    # Training observations use only +phi.  This held-out -phi slice measures
    # whether the physics constraint really transfers sign information, rather
    # than merely improving interpolation on already sampled controls.
    reflected_points = [HallPoint(float(u), 1.2, -.32*np.pi) for u in interactions]
    reflected_truth = np.asarray([synthetic_hall_mean(point, 1.2, .10) for point in reflected_points])
    reflected_active, reflected_active_var = active_model.predict(reflected_points)
    reflected_unconstrained, _ = unconstrained_model.predict(reflected_points)
    figure, axis = plt.subplots(figsize=(9, 5.6), dpi=120)
    axis.plot(interactions, reflected_truth, color="black", linewidth=2, label="held-out synthetic truth at -phi")
    axis.plot(interactions, reflected_active, color="#0072B2", label="flux-odd constrained GP")
    axis.fill_between(interactions, reflected_active-1.96*np.sqrt(reflected_active_var),
                      reflected_active+1.96*np.sqrt(reflected_active_var), color="#0072B2", alpha=.18)
    axis.plot(interactions, reflected_unconstrained, color="#CC79A7", linestyle="-.",
              label="same data, unconstrained GP")
    axis.set(xlabel="interaction U / t_x", ylabel="Hall imbalance D_H", title="Held-out flux-reversal generalization")
    axis.grid(alpha=.3); axis.legend(); figure.tight_layout()
    figure.savefig(RESULTS / "hall_flux_reversal_generalization.png"); plt.close(figure)

    figure, axis = plt.subplots(figsize=(8, 5.6), dpi=120)
    grid = np.asarray([point.vector() for point in candidates])
    axis.scatter(grid[:, 0], grid[:, 1], color="#d0d0d0", s=14, label="candidate controls")
    axis.scatter([x.point.interaction for x in random], [x.point.synthetic_tunnelling for x in random],
                 color="#D55E00", s=24, alpha=.65, label="random scan")
    axis.scatter([x.point.interaction for x in active], [x.point.synthetic_tunnelling for x in active],
                 color="#0072B2", s=24, alpha=.8, label="active selections")
    axis.set(xlabel="U / t_x", ylabel="t_y / t_x", title="Measurement budget allocation")
    axis.grid(alpha=.3); axis.legend(); figure.tight_layout()
    figure.savefig(RESULTS / "hall_active_sampling.png"); plt.close(figure)

    summary = {"warning": "All values are synthetic planning data, not experimental results.", "budget": len(active),
               "active_slice_rmse": float(np.sqrt(np.mean((active_mean-truth)**2))),
               "random_slice_rmse": float(np.sqrt(np.mean((random_mean-truth)**2))),
               "flux_reversal_constrained_rmse": float(np.sqrt(np.mean((reflected_active-reflected_truth)**2))),
               "flux_reversal_unconstrained_rmse": float(np.sqrt(np.mean((reflected_unconstrained-reflected_truth)**2))),
               "true_90_percent_onset": plateau_onset(interactions, truth, universal),
               "active_90_percent_onset": plateau_onset(interactions, active_mean, universal),
               "random_90_percent_onset": plateau_onset(interactions, random_mean, universal)}
    (RESULTS / "hall_active_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
