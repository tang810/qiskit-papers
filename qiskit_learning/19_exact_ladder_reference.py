"""Generate a small-system exact-diagonalization Hall-response reference."""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from hall_active_learning import HallPoint
from hall_ladder_exact import ExactLadder


def main() -> None:
    ladder = ExactLadder()
    interactions = np.linspace(0., 8., 81)
    current, polarization, imbalance = [], [], []
    for interaction in interactions:
        jx, py, dh = ladder.observables_after_quench(HallPoint(float(interaction), 1.2, .32*np.pi))
        current.append(jx); polarization.append(py); imbalance.append(dh)
    results = Path("results"); results.mkdir(exist_ok=True)
    figure, axis = plt.subplots(figsize=(9, 5.4), dpi=120)
    axis.plot(interactions, current, label="J_x")
    axis.plot(interactions, polarization, label="P_y")
    axis.plot(interactions, imbalance, label="D_H=P_y/J_x")
    axis.set(xlabel="interaction U / t_x", title="Three-rung exact-diagonalization quench reference")
    axis.grid(alpha=.3); axis.legend(); figure.tight_layout()
    figure.savefig(results / "hall_exact_two_rung_reference.png"); plt.close(figure)
    print("Wrote results/hall_exact_two_rung_reference.png")


if __name__ == "__main__":
    main()
