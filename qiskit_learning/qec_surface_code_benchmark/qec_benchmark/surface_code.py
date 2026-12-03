from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pymatching
import stim


@dataclass(frozen=True)
class SurfaceCodeResult:
    distance: int
    rounds: int
    physical_error_rate: float
    shots: int
    raw_logical_failures: int
    decoded_logical_failures: int

    @property
    def raw_logical_error_rate(self) -> float:
        return self.raw_logical_failures / self.shots

    @property
    def logical_error_rate(self) -> float:
        return self.decoded_logical_failures / self.shots

    @property
    def logical_error_standard_error(self) -> float:
        p = self.logical_error_rate
        return float(np.sqrt(p * (1 - p) / self.shots))

    @property
    def logical_error_95_upper_bound(self) -> float:
        """Conservative zero-count upper bound; prevents treating no observed failures as p_L=0."""
        if self.decoded_logical_failures == 0:
            return 3.0 / self.shots
        return min(1.0, self.logical_error_rate + 1.96 * self.logical_error_standard_error)

    def as_dict(self) -> dict:
        return {"distance": self.distance, "rounds": self.rounds, "physical_error_rate": self.physical_error_rate,
                "shots": self.shots, "raw_logical_failures": self.raw_logical_failures,
                "decoded_logical_failures": self.decoded_logical_failures, "raw_logical_error_rate": self.raw_logical_error_rate,
                "logical_error_rate": self.logical_error_rate, "logical_error_standard_error": self.logical_error_standard_error,
                "logical_error_95_upper_bound": self.logical_error_95_upper_bound,
                "noise_model": "Stim generated circuit-level depolarizing noise"}


def make_rotated_memory_circuit(distance: int, rounds: int, physical_error_rate: float) -> stim.Circuit:
    if distance < 3 or distance % 2 == 0:
        raise ValueError("distance must be an odd integer >= 3")
    if rounds < 1:
        raise ValueError("rounds must be positive")
    if not 0 <= physical_error_rate <= 0.1:
        raise ValueError("physical_error_rate must be in [0, 0.1]")
    return stim.Circuit.generated(
        "surface_code:rotated_memory_x",
        distance=distance,
        rounds=rounds,
        after_clifford_depolarization=physical_error_rate,
        before_round_data_depolarization=physical_error_rate,
        before_measure_flip_probability=physical_error_rate,
        after_reset_flip_probability=physical_error_rate,
    )


def run_surface_code_experiment(distance: int, physical_error_rate: float, shots: int, seed: int, rounds: int | None = None) -> SurfaceCodeResult:
    """Sample detector events and decode them; no truth-error locations are exposed to the decoder."""
    rounds = distance if rounds is None else rounds
    circuit = make_rotated_memory_circuit(distance, rounds, physical_error_rate)
    sampler = circuit.compile_detector_sampler(seed=seed)
    detectors, observables = sampler.sample(shots, separate_observables=True)
    matching = pymatching.Matching.from_detector_error_model(circuit.detector_error_model(decompose_errors=True))
    predicted_observables = matching.decode_batch(detectors)
    raw_failures = int(np.count_nonzero(np.any(observables, axis=1)))
    decoded_failures = int(np.count_nonzero(np.any(predicted_observables != observables, axis=1)))
    return SurfaceCodeResult(distance, rounds, physical_error_rate, shots, raw_failures, decoded_failures)
