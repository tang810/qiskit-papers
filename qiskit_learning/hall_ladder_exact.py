"""Exact-diagonalization reference for a small interacting Hall ladder.

The model is the two-leg Harper--Hofstadter--Hubbard ladder used in the Hall
response study, restricted to two real-space rungs and a fixed particle-number
sector.  It is a physically derived *small-system* reference for validating
the active-learning interface; it is not a thermodynamic-limit replacement for
DMRG/TDVP or an experimental model.
"""
from __future__ import annotations

from itertools import combinations
import numpy as np

from hall_active_learning import HallObservation, HallPoint


def _basis(number_modes: int, particles: int) -> tuple[int, ...]:
    return tuple(sum(1 << mode for mode in occupied) for occupied in combinations(range(number_modes), particles))


def _bilinear(basis: tuple[int, ...], create: int, annihilate: int) -> np.ndarray:
    """Matrix of c_create^dagger c_annihilate in a fixed-N Fock basis."""
    index = {state: location for location, state in enumerate(basis)}
    matrix = np.zeros((len(basis), len(basis)), dtype=complex)
    for column, state in enumerate(basis):
        if not (state & (1 << annihilate)) or (state & (1 << create) and create != annihilate):
            continue
        after_annihilate = state ^ (1 << annihilate)
        sign = (-1) ** ((state & ((1 << annihilate) - 1)).bit_count())
        sign *= (-1) ** ((after_annihilate & ((1 << create) - 1)).bit_count())
        final = after_annihilate | (1 << create)
        matrix[index[final], column] = sign
    return matrix


class ExactLadder:
    """Small fixed-particle interacting ladder with a quench tilt.

    The default has three rungs: two rungs can make the transverse Hall
    polarization vanish by a finite-size symmetry for this preparation.
    """
    def __init__(self, particles: int = 2, rungs: int = 3, tx: float = 1.0, tilt: float = .5) -> None:
        if rungs < 2 or particles <= 0 or particles >= 2 * rungs:
            raise ValueError("require at least two rungs and 0 < particles < 2*rungs")
        self.tx, self.tilt = float(tx), float(tilt)
        self.rungs, self.particles = int(rungs), int(particles)
        self.modes, self.basis = 2 * self.rungs, _basis(2 * self.rungs, particles)
        self.dimension = len(self.basis)
        self._bilinears = {(p, q): _bilinear(self.basis, p, q) for p in range(self.modes) for q in range(self.modes)}

    @staticmethod
    def mode(rung: int, leg: int) -> int:
        return 2 * rung + leg

    def _number(self, rung: int, leg: int) -> np.ndarray:
        mode = self.mode(rung, leg)
        return self._bilinears[(mode, mode)]

    def hamiltonian(self, point: HallPoint, include_tilt: bool = False) -> np.ndarray:
        """Return H before or after the longitudinal quench."""
        ty, phi, interaction = point.synthetic_tunnelling, point.flux, point.interaction
        hamiltonian = np.zeros((self.dimension, self.dimension), dtype=complex)
        for rung in range(self.rungs - 1):
            for leg in range(2):
                left, right = self.mode(rung, leg), self.mode(rung + 1, leg)
                hamiltonian -= self.tx * (self._bilinears[(right, left)] + self._bilinears[(left, right)])
        for rung in range(self.rungs):
            lower, upper = self.mode(rung, 0), self.mode(rung, 1)
            hopping = np.exp(1j * phi * rung) * self._bilinears[(lower, upper)]
            hamiltonian -= ty * (hopping + hopping.conj().T)
            hamiltonian += interaction * (self._number(rung, 0) @ self._number(rung, 1))
            if include_tilt:
                hamiltonian -= self.tilt * rung * (self._number(rung, 0) + self._number(rung, 1))
        return hamiltonian

    def observables_after_quench(self, point: HallPoint, time: float = 2.0) -> tuple[float, float, float]:
        """Return (J_x, P_y, D_H) after a tilt quench from the ground state."""
        before = self.hamiltonian(point, include_tilt=False)
        energies, vectors = np.linalg.eigh(before)
        initial = vectors[:, 0]
        after = self.hamiltonian(point, include_tilt=True)
        after_energies, after_vectors = np.linalg.eigh(after)
        state = after_vectors @ (np.exp(-1j * after_energies * time) * (after_vectors.conj().T @ initial))
        current = np.zeros_like(after)
        for rung in range(self.rungs - 1):
            for leg in range(2):
                left, right = self.mode(rung, leg), self.mode(rung + 1, leg)
                current += 1j * self.tx * (self._bilinears[(right, left)] - self._bilinears[(left, right)])
        polarization = sum(self._number(rung, 0) - self._number(rung, 1) for rung in range(self.rungs)) / self.particles
        initial_polarization = float(np.real(np.vdot(initial, polarization @ initial)))
        measured_current = float(np.real(np.vdot(state, current @ state)))
        measured_polarization = float(np.real(np.vdot(state, polarization @ state)) - initial_polarization)
        imbalance = measured_polarization / measured_current if abs(measured_current) > 1e-9 else float("nan")
        return measured_current, measured_polarization, float(imbalance)


# Compatibility alias for notebooks created before the three-rung default.
ExactTwoRungLadder = ExactLadder


class NoisyExactLadderExperiment:
    """Finite-system ED oracle with declared observation noise.

    This is more physical than the analytic planning surrogate but still not a
    many-tube, finite-temperature experiment.  Controls whose longitudinal
    current is too small are rejected because P_y/J_x is ill-conditioned.
    """
    def __init__(self, ladder: ExactLadder | None = None, base_noise: float = .06,
                 minimum_abs_current: float = .05, seed: int = 20260921) -> None:
        self.ladder = ExactLadder() if ladder is None else ladder
        self.base_noise, self.minimum_abs_current = float(base_noise), float(minimum_abs_current)
        self._rng = np.random.default_rng(seed)

    def is_stable(self, point: HallPoint) -> bool:
        current, _, _ = self.ladder.observables_after_quench(point, time=point.time)
        return abs(current) >= self.minimum_abs_current

    def measure(self, point: HallPoint, shots: int = 500) -> HallObservation:
        if shots <= 0:
            raise ValueError("shots must be positive")
        current, _, imbalance = self.ladder.observables_after_quench(point, time=point.time)
        if abs(current) < self.minimum_abs_current:
            raise ValueError("current is too small for a stable Hall-imbalance ratio")
        standard_error = self.base_noise / np.sqrt(shots / 100.)
        return HallObservation(point, float(imbalance + self._rng.normal(0., standard_error)), standard_error, shots)
