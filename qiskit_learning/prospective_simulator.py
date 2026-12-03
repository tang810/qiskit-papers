"""Declared synthetic prospective Hall campaigns driven by released DMRG data.

The simulator is for algorithm and operations development only.  Its run time,
failure and drift parameters are assumptions, written into every summary; none
are inferred from laboratory logs.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np

from dmrg_s10_oracle import InterpolatedDmrgExperiment
from hall_active_learning import (FluxOddGaussianProcess, HallObservation, HallPoint,
                                  choose_information_point, choose_max_variance_point)


@dataclass(frozen=True)
class SyntheticRunRecord:
    attempt: int
    policy: str
    point: HallPoint
    hall_imbalance: float | None
    standard_error: float | None
    shots: int
    duration_minutes: float
    quality_flag: str
    failure_reason: str
    run_id: str
    calibration_id: str


class SyntheticProspectiveExperiment:
    """DMRG interpolation with explicitly declared operations-model assumptions."""
    def __init__(self, oracle: InterpolatedDmrgExperiment, *, seed: int, failure_probability: float = .06,
                 drift_amplitude: float = .025, base_duration_minutes: float = 8., shots: int = 500) -> None:
        if not 0 <= failure_probability < 1 or drift_amplitude < 0 or base_duration_minutes <= 0 or shots <= 0:
            raise ValueError("invalid synthetic operations-model parameters")
        self.oracle, self.failure_probability, self.drift_amplitude = oracle, float(failure_probability), float(drift_amplitude)
        self.base_duration_minutes, self.shots = float(base_duration_minutes), int(shots)
        self.rng, self.seed = np.random.default_rng(seed), int(seed)

    def attempt(self, point: HallPoint, attempt: int, policy: str) -> SyntheticRunRecord:
        # Long waits and weak transverse tunnelings are deliberately more costly;
        # this is an exposed cost model, not a measured apparatus law.
        duration = self.base_duration_minutes + .012 * self.shots + 1.0 * point.time + .7 / point.synthetic_tunnelling
        calibration_id = f"SIM-CAL-{self.seed:04d}-{attempt // 8:03d}"
        run_id = f"SIM-{self.seed:04d}-{attempt:04d}"
        if self.rng.random() < self.failure_probability:
            return SyntheticRunRecord(attempt, policy, point, None, None, self.shots, duration, "rejected",
                                      "synthetic_preparation_or_imaging_failure", run_id, calibration_id)
        measured = self.oracle.measure(point, shots=self.shots)
        drift = self.drift_amplitude * math.sin(attempt / 5.)
        return SyntheticRunRecord(attempt, policy, point, measured.hall_imbalance + drift, measured.standard_error,
                                  self.shots, duration, "accepted", "", run_id, calibration_id)


def run_synthetic_prospective_campaign(experiment: SyntheticProspectiveExperiment, candidates: list[HallPoint], *,
                                       accepted_budget: int = 30, initial_count: int = 6, policy: str = "active",
                                       seed: int = 17, hybrid_switch_count: int = 15) -> tuple[list[HallObservation], list[SyntheticRunRecord]]:
    """Run a simulated campaign to an *accepted-measurement* budget.

    Rejected attempts consume time but never leak a response into the learner.
    This makes the cost comparison conditional on explicit synthetic assumptions.
    """
    if not 0 < initial_count <= accepted_budget <= len(candidates):
        raise ValueError("invalid campaign budget")
    if policy not in {"active", "variance", "hybrid", "random"}:
        raise ValueError("unknown policy")
    rng = np.random.default_rng(seed)
    observations: list[HallObservation] = []
    records: list[SyntheticRunRecord] = []
    sampled: set[HallPoint] = set()
    queued = list(rng.choice(len(candidates), initial_count, replace=False))
    attempt = 0
    while len(observations) < accepted_budget:
        if queued:
            point = candidates[queued.pop(0)]
        elif policy == "random":
            remaining = [candidate for candidate in candidates if candidate not in sampled]
            point = remaining[int(rng.integers(len(remaining)))]
        else:
            model = FluxOddGaussianProcess().fit(observations)
            if policy == "active" or (policy == "hybrid" and len(observations) < hybrid_switch_count):
                point = choose_information_point(model, candidates, sampled)
            else:
                point = choose_max_variance_point(model, candidates, sampled)
        record = experiment.attempt(point, attempt, policy); records.append(record); attempt += 1
        if record.quality_flag == "accepted":
            observations.append(HallObservation(point, float(record.hall_imbalance), float(record.standard_error), record.shots))
            sampled.add(point)
    return observations, records
