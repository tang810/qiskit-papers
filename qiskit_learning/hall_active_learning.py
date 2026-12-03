"""Physics-constrained active learning for a synthetic Hall-response experiment.

``SyntheticHallExperiment`` is a reproducible planning sandbox, not an
experimental-data generator. Real measurements can be loaded with
``load_observations_csv`` and passed to the same Gaussian-process learner.
The signed Hall-response proxy D_H=P_y/J_x obeys flux-reversal oddness and
tends to 2/t_y*tan(phi/2) at strong interaction in the idealized reference
limit used here.  It is not itself a directly measured Hall voltage or Hall
resistance.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
import numpy as np


@dataclass(frozen=True)
class HallPoint:
    """Dimensionless controls of one quench measurement."""
    interaction: float
    synthetic_tunnelling: float
    flux: float
    time: float = 3.0  # dimensionless tau in units of hbar/t_x
    density: float = 1.0  # normalized particle density n; 1 is a planning reference

    def vector(self) -> np.ndarray:
        return np.array([self.interaction, self.synthetic_tunnelling, self.flux, self.time, self.density], dtype=float)


@dataclass(frozen=True)
class HallObservation:
    """One estimated Hall imbalance and its standard error."""
    point: HallPoint
    hall_imbalance: float
    standard_error: float
    shots: int


@dataclass(frozen=True)
class HallRatioEstimate:
    """Delta-method estimate for the proxy ``P_y / J_x``.

    An invalid result is deliberately represented by NaNs.  Calling code must
    retain and report these exclusions rather than silently converting them to
    a large, unstable finite ratio.
    """
    value: float
    standard_error: float
    valid: bool
    current_signal_to_noise: float


def propagate_hall_ratio(polarization: float, polarization_error: float, current: float, current_error: float,
                         *, covariance: float = 0.0, min_abs_current: float = 1e-9,
                         min_current_sigma: float = 3.0) -> HallRatioEstimate:
    """Propagate uncertainty for ``P_y/J_x`` and gate a near-zero denominator.

    The first-order variance includes a supplied covariance term.  A ratio is
    rejected whenever ``|J_x|`` fails either an absolute floor or a declared
    signal-to-noise requirement; this is preferable to reporting a numerically
    impressive but statistically meaningless Hall proxy.
    """
    values = np.asarray([polarization, polarization_error, current, current_error, covariance], dtype=float)
    if not np.all(np.isfinite(values)) or polarization_error < 0 or current_error < 0:
        raise ValueError("ratio inputs must be finite and standard errors non-negative")
    if min_abs_current < 0 or min_current_sigma < 0:
        raise ValueError("current stability thresholds must be non-negative")
    snr = abs(current) / max(current_error, np.finfo(float).eps)
    if abs(current) <= max(min_abs_current, min_current_sigma * current_error):
        return HallRatioEstimate(float("nan"), float("nan"), False, float(snr))
    value = polarization / current
    variance = ((polarization_error / current) ** 2
                + (polarization * current_error / current**2) ** 2
                - 2.0 * polarization * covariance / current**3)
    if variance < -1e-12:
        raise ValueError("ratio covariance yields a negative variance")
    return HallRatioEstimate(float(value), float(np.sqrt(max(variance, 0.0))), True, float(snr))


def universal_hall_imbalance(point: HallPoint) -> float:
    """Strong-interaction prediction with t_x=1."""
    return float(2.0 / point.synthetic_tunnelling * np.tan(point.flux / 2.0))


def synthetic_hall_mean(point: HallPoint, temperature: float = 1.2, detuning: float = 0.0) -> float:
    """Transparent crossover surrogate for offline protocol development only."""
    if point.interaction < 0 or point.synthetic_tunnelling <= 0 or point.time < 0 or point.density <= 0:
        raise ValueError("interaction/time must be non-negative; tunnelling and density must be positive")
    crossover = 1.7 + 0.45 * temperature + 0.7 / point.synthetic_tunnelling + 0.35 * (point.density - 1.0)
    width = 0.55 + 0.12 * temperature
    saturation = 1.0 / (1.0 + np.exp(-(point.interaction - crossover) / width))
    finite_temperature_reduction = 1.0 - 0.10 * temperature / (1.0 + point.synthetic_tunnelling)
    transient = (1.0 - np.exp(-point.time / .8)) * (1.0 + .08*np.exp(-point.time / 2.)*np.sin(2.*point.time))
    density_correction = 1.0 - 0.08 * (point.density - 1.0) ** 2
    return float(universal_hall_imbalance(point) * saturation * finite_temperature_reduction * density_correction * (1.0 - 0.08 * detuning**2) * transient)


class SyntheticHallExperiment:
    """Shot-noise-like oracle for developing a measurement policy off apparatus."""
    def __init__(self, temperature: float = 1.2, detuning: float = 0.10, base_noise: float = 0.16,
                 seed: int = 20260921) -> None:
        self.temperature, self.detuning, self.base_noise = float(temperature), float(detuning), float(base_noise)
        self._rng = np.random.default_rng(seed)

    def measure(self, point: HallPoint, shots: int = 500) -> HallObservation:
        if shots <= 0:
            raise ValueError("shots must be positive")
        standard_error = self.base_noise * (1.0 + 0.25 / point.synthetic_tunnelling) / np.sqrt(shots / 100.0)
        return HallObservation(point, float(synthetic_hall_mean(point, self.temperature, self.detuning) +
                                             self._rng.normal(0.0, standard_error)), standard_error, shots)


def load_observations_csv(path: str | Path) -> list[HallObservation]:
    """Read real-data summaries with the documented CSV schema."""
    required = {"interaction", "synthetic_tunnelling", "flux", "hall_imbalance", "standard_error", "shots"}
    with Path(path).open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise ValueError(f"CSV must include {sorted(required)}")
        result = [HallObservation(HallPoint(float(row["interaction"]), float(row["synthetic_tunnelling"]), float(row["flux"]),
                                              float(row.get("time", 3.0)), float(row.get("density", 1.0))),
                                  float(row["hall_imbalance"]), float(row["standard_error"]), int(row["shots"]))
                  for row in reader]
    if not result:
        raise ValueError("CSV contains no observations")
    return result


class FluxOddGaussianProcess:
    """Dependency-free RBF GP, optionally enforcing Hall flux oddness.

    ``enforce_flux_odd=False`` is intentionally available as an ablation
    baseline.  It uses exactly the same kernel and noise model but receives no
    reflected data, making the benefit of the physics prior measurable.
    """
    def __init__(self, length_scales: tuple[float, float, float, float, float] = (1.6, 0.45, 0.35, 1.2, 0.25),
                 amplitude: float = 1.0, jitter: float = 1e-8, enforce_flux_odd: bool = True) -> None:
        self.length_scales, self.amplitude, self.jitter = np.asarray(length_scales), float(amplitude), float(jitter)
        self.enforce_flux_odd = bool(enforce_flux_odd)
        self._x = self._chol = self._alpha = None

    def _kernel(self, first: np.ndarray, second: np.ndarray) -> np.ndarray:
        scaled = (first[:, None, :] - second[None, :, :]) / self.length_scales
        return self.amplitude**2 * np.exp(-0.5 * np.sum(scaled**2, axis=2))

    def fit(self, observations: list[HallObservation]) -> "FluxOddGaussianProcess":
        if not observations:
            raise ValueError("at least one observation is required")
        original_x = np.vstack([item.point.vector() for item in observations])
        values = np.asarray([item.hall_imbalance for item in observations])
        errors = np.asarray([max(item.standard_error, 1e-6) for item in observations])
        if self.enforce_flux_odd:
            reflected_x = original_x.copy(); reflected_x[:, 2] *= -1.0
            self._x = np.vstack([original_x, reflected_x])
            y, noise = np.concatenate([values, -values]), np.concatenate([errors, errors])
        else:
            self._x, y, noise = original_x, values, errors
        covariance = self._kernel(self._x, self._x) + np.diag(noise**2 + self.jitter)
        self._chol = np.linalg.cholesky(covariance)
        self._alpha = np.linalg.solve(self._chol.T, np.linalg.solve(self._chol, y))
        return self

    def predict(self, points: list[HallPoint]) -> tuple[np.ndarray, np.ndarray]:
        if self._x is None:
            raise RuntimeError("fit must be called before predict")
        x_star = np.vstack([item.vector() for item in points])
        cross = self._kernel(self._x, x_star)
        mean = cross.T @ self._alpha
        projected = np.linalg.solve(self._chol, cross)
        variance = np.maximum(self.amplitude**2 - np.sum(projected**2, axis=0), 1e-12)
        return mean, variance

    def predict_covariance(self, points: list[HallPoint]) -> tuple[np.ndarray, np.ndarray]:
        """Return posterior mean and joint latent covariance at ``points``.

        A joint covariance, rather than independent error bars, is required
        when reporting uncertainty on a *derived* quantity such as the first
        point at which a response reaches its plateau threshold.
        """
        if self._x is None:
            raise RuntimeError("fit must be called before predict_covariance")
        x_star = np.vstack([item.vector() for item in points])
        cross = self._kernel(self._x, x_star)
        mean = cross.T @ self._alpha
        projected = np.linalg.solve(self._chol, cross)
        covariance = self._kernel(x_star, x_star) - projected.T @ projected
        covariance = (covariance + covariance.T) / 2.0
        covariance += np.eye(len(points)) * self.jitter
        return mean, covariance


def make_candidate_grid(interactions: np.ndarray, tunnelings: np.ndarray, flux: float = 0.32 * np.pi,
                        times: np.ndarray | None = None, densities: np.ndarray | None = None) -> list[HallPoint]:
    if flux == 0:
        raise ValueError("use nonzero flux: Hall-response sign information would vanish")
    times = np.asarray([3.0] if times is None else times, dtype=float)
    densities = np.asarray([1.0] if densities is None else densities, dtype=float)
    if np.any(times < 0):
        raise ValueError("candidate times must be non-negative")
    if np.any(densities <= 0):
        raise ValueError("candidate densities must be positive")
    return [HallPoint(float(u), float(ty), float(flux), float(time), float(density))
            for density in densities for time in times for ty in tunnelings for u in interactions]


def choose_information_point(model: FluxOddGaussianProcess, candidates: list[HallPoint], sampled: set[HallPoint],
                             plateau_fraction: float = 0.9) -> HallPoint:
    """Choose an uncertain point close to the estimated universal-plateau onset."""
    remaining = [point for point in candidates if point not in sampled]
    if not remaining:
        raise RuntimeError("candidate grid exhausted")
    mean, variance = model.predict(remaining)
    plateau = np.asarray([universal_hall_imbalance(point) for point in remaining])
    distance = np.abs(np.abs(mean) / np.maximum(np.abs(plateau), 1e-9) - plateau_fraction)
    return remaining[int(np.argmax(variance * (0.35 + np.exp(-0.5 * (distance / 0.22)**2))))]


def choose_max_variance_point(model: FluxOddGaussianProcess, candidates: list[HallPoint],
                              sampled: set[HallPoint]) -> HallPoint:
    """Model-agnostic active baseline: select the most uncertain stable control.

    It retains the flux-odd posterior constraint but deliberately does not use
    the thermodynamic universal-plateau acquisition prior.
    """
    remaining = [point for point in candidates if point not in sampled]
    if not remaining:
        raise RuntimeError("candidate grid exhausted")
    _, variance = model.predict(remaining)
    return remaining[int(np.argmax(variance))]


def plateau_onset(interactions: np.ndarray, response: np.ndarray, universal_value: float, fraction: float = 0.9) -> float:
    """First interaction at which |D_H| reaches a chosen plateau fraction."""
    reached = np.flatnonzero(np.abs(response) / max(abs(universal_value), 1e-12) >= fraction)
    return float(interactions[reached[0]]) if reached.size else float("nan")


def finite_window_plateau_reference(response: np.ndarray, tail_points: int = 5) -> float:
    """Robust finite-window plateau reference for a monotonic control sweep.

    This is useful where the observable has a known rescaling (for example a
    released figure curve) and therefore should not be compared directly to a
    bare analytic ``D_H`` formula.  It is a declared empirical endpoint, not a
    claim about the infinite-interaction limit.
    """
    response = np.asarray(response, dtype=float)
    if response.ndim != 1 or len(response) < tail_points or tail_points < 1:
        raise ValueError("response must contain at least tail_points values")
    if not np.all(np.isfinite(response)):
        raise ValueError("response must be finite")
    return float(np.median(response[-tail_points:]))


def posterior_plateau_onsets(model: FluxOddGaussianProcess, points: list[HallPoint], *, plateau_reference: float,
                              fraction: float = .9, samples: int = 400, seed: int = 0) -> np.ndarray:
    """Sample the posterior distribution of a finite-grid plateau onset.

    The returned array retains ``NaN`` draws that never reach the threshold;
    callers must report their frequency rather than silently discarding them.
    """
    if samples < 1 or plateau_reference == 0:
        raise ValueError("samples must be positive and plateau_reference nonzero")
    interactions = np.asarray([point.interaction for point in points])
    if np.any(np.diff(interactions) < 0):
        raise ValueError("points must be sorted by interaction")
    mean, covariance = model.predict_covariance(points)
    draws = np.random.default_rng(seed).multivariate_normal(mean, covariance, size=samples, method="eigh")
    return np.asarray([plateau_onset(interactions, draw, plateau_reference, fraction) for draw in draws])


def summarize_plateau_onsets(onsets: np.ndarray) -> dict[str, float]:
    """Summarize onset draws without hiding draws that miss the threshold."""
    onsets = np.asarray(onsets, dtype=float)
    if onsets.ndim != 1 or not len(onsets):
        raise ValueError("onsets must be a nonempty one-dimensional array")
    finite = onsets[np.isfinite(onsets)]
    if not len(finite):
        return {"finite_onset_fraction": 0.0, "no_onset_fraction": 1.0,
                "median": float("nan"), "lower_95": float("nan"), "upper_95": float("nan"), "interval_width_95": float("inf")}
    lower, upper = np.quantile(finite, [.025, .975])
    return {"finite_onset_fraction": float(len(finite) / len(onsets)), "no_onset_fraction": float(1. - len(finite) / len(onsets)),
            "median": float(np.median(finite)), "lower_95": float(lower), "upper_95": float(upper),
            "interval_width_95": float(upper - lower)}


def run_campaign(experiment: SyntheticHallExperiment, candidates: list[HallPoint], initial_count: int = 6,
                 total_count: int = 30, shots: int = 500, policy: str = "active", seed: int = 17,
                 hybrid_switch_count: int = 15) -> list[HallObservation]:
    """Run physics-aware active learning or a randomized scan baseline."""
    if not 0 < initial_count <= total_count <= len(candidates):
        raise ValueError("require 0 < initial_count <= total_count <= number of candidates")
    if policy == "uniform":
        # A fixed equal-spaced control sweep is a real experimental baseline,
        # not a randomized surrogate for one.  The candidate list is generated
        # in deterministic control order, so this is reproducible and uses the
        # same number of oracle calls as every other policy.
        indices = np.rint(np.linspace(0, len(candidates) - 1, total_count)).astype(int)
        if len(np.unique(indices)) != total_count:
            raise ValueError("uniform policy requires at least total_count distinct candidates")
        return [experiment.measure(candidates[index], shots) for index in indices]
    rng = np.random.default_rng(seed)
    observations = [experiment.measure(candidates[i], shots) for i in rng.choice(len(candidates), initial_count, replace=False)]
    sampled = {item.point for item in observations}
    while len(observations) < total_count:
        if policy == "active":
            point = choose_information_point(FluxOddGaussianProcess().fit(observations), candidates, sampled)
        elif policy == "variance":
            point = choose_max_variance_point(FluxOddGaussianProcess().fit(observations), candidates, sampled)
        elif policy == "hybrid":
            model = FluxOddGaussianProcess().fit(observations)
            point = (choose_information_point(model, candidates, sampled) if len(observations) < hybrid_switch_count
                     else choose_max_variance_point(model, candidates, sampled))
        elif policy == "random":
            remaining = [point for point in candidates if point not in sampled]
            point = remaining[int(rng.integers(len(remaining)))]
        else:
            raise ValueError("policy must be 'active', 'variance', 'hybrid', 'random', or 'uniform'")
        observations.append(experiment.measure(point, shots)); sampled.add(point)
    return observations


def evaluate_holdout(train: list[HallObservation], test: list[HallObservation],
                     enforce_flux_odd: bool = True) -> dict[str, float]:
    """Evaluate a fitted GP on an untouched observation set.

    Predictive variance is combined with the reported measurement standard
    error before computing coverage, so a 95% interval refers to a future noisy
    measurement rather than only the latent response function.
    """
    if not train or not test:
        raise ValueError("both train and test observations are required")
    model = FluxOddGaussianProcess(enforce_flux_odd=enforce_flux_odd).fit(train)
    mean, latent_variance = model.predict([item.point for item in test])
    observed = np.asarray([item.hall_imbalance for item in test])
    measurement_variance = np.asarray([item.standard_error**2 for item in test])
    total_standard_deviation = np.sqrt(latent_variance + measurement_variance)
    error = mean - observed
    return {"rmse": float(np.sqrt(np.mean(error**2))),
            "normalized_rmse": float(np.sqrt(np.mean((error / total_standard_deviation)**2))),
            "coverage_95": float(np.mean(np.abs(error) <= 1.96 * total_standard_deviation)),
            "mean_predictive_standard_deviation": float(np.mean(total_standard_deviation)),
            "test_points": float(len(test))}
