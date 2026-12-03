"""Reusable finite-precision oracle built from released Fig. S10B DMRG data."""
from __future__ import annotations

import numpy as np
from hall_active_learning import HallObservation, HallPoint
from zenodo_hall_data import read_figs10_tube_average


def load_s10b_tube_average(path: str = "data/zenodo_7485725/FigS10/FigS10.csv",
                            total_atoms_thousands: int = 25) -> tuple[np.ndarray, np.ndarray]:
    points = read_figs10_tube_average(path, "B", total_atoms_thousands)
    return np.asarray([item.control for item in points]), np.asarray([item.hall_imbalance for item in points])


class InterpolatedDmrgExperiment:
    """DMRG interpolation plus explicitly synthetic measurement precision."""
    def __init__(self, control: np.ndarray, values: np.ndarray, seed: int = 20260921,
                 observation_error_at_100_shots: float = .05) -> None:
        self.control, self.values = np.asarray(control), np.asarray(values)
        self.observation_error_at_100_shots = float(observation_error_at_100_shots)
        self.rng = np.random.default_rng(seed)

    def measure(self, point: HallPoint, shots: int = 500) -> HallObservation:
        if shots <= 0:
            raise ValueError("shots must be positive")
        value = float(np.interp(point.interaction, self.control, self.values))
        standard_error = self.observation_error_at_100_shots / np.sqrt(shots / 100.)
        return HallObservation(point, float(value + self.rng.normal(0., standard_error)), standard_error, shots)
