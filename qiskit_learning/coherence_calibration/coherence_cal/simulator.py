from __future__ import annotations
from datetime import datetime, timezone
from dataclasses import replace
import numpy as np

from .config import Config
from .models import coherence_model, rabi_model


def simulate_scan(config: Config, kind: str, rng: np.random.Generator, fault: str | None = None, drift_fraction: float = 0.0,
                  parameter_overrides: dict[str, float] | None = None) -> dict:
    """Generate sealed synthetic measurement data; analysis receives only the returned observations."""
    truth = config.truth
    parameter_overrides = parameter_overrides or {}
    rabi_frequency = parameter_overrides.get("rabi_frequency_mhz", truth.rabi_frequency_mhz * (1 + drift_fraction))
    detuning = parameter_overrides.get("detuning_mhz", truth.detuning_mhz * (1 + drift_fraction))
    t2star = parameter_overrides.get("t2star_us", truth.t2star_us)
    t2echo = parameter_overrides.get("t2_echo_us", truth.t2_echo_us)
    if kind == "rabi":
        times = np.asarray(config.experiment.rabi_times_us, dtype=float)
        probability = rabi_model(times, rabi_frequency, truth.contrast, truth.offset)
    elif kind in {"ramsey", "echo"}:
        times = np.asarray(config.experiment.coherence_times_us, dtype=float)
        t2 = t2star if kind == "ramsey" else t2echo
        probability = coherence_model(times, detuning, t2, truth.contrast, truth.offset)
    else:
        raise ValueError(f"Unknown experiment kind: {kind}")
    shots = np.full(len(times), config.experiment.shots_per_point, dtype=int)
    if fault == "short_acquisition":
        shots[:] = 40
    if fault == "failed_run":
        failed = np.ones(len(times), dtype=bool)
        counts = np.zeros(len(times), dtype=int)
    else:
        failed = np.zeros(len(times), dtype=bool)
        counts = rng.binomial(shots, np.clip(probability, 0, 1))
    return {
        "metadata": {"kind": kind, "source": "synthetic_digital_twin", "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                     "fault": fault, "drift_fraction": drift_fraction},
        "time_us": times.tolist(), "excited_counts": counts.tolist(), "shots": shots.tolist(), "failed": failed.astype(int).tolist(),
    }


def append_adaptive_point(scan: dict, config: Config, time_us: float, rng: np.random.Generator,
                          parameter_overrides: dict[str, float]) -> dict:
    """Add one approved-in-simulation point to an existing scan without exposing truth to analysis."""
    kind = scan["metadata"]["kind"]
    if kind == "rabi":
        experiment = replace(config.experiment, rabi_times_us=(time_us,))
    else:
        experiment = replace(config.experiment, coherence_times_us=(time_us,))
    point = simulate_scan(replace(config, experiment=experiment), kind, rng, parameter_overrides=parameter_overrides)
    merged = {key: list(scan[key]) + list(point[key]) for key in ("time_us", "excited_counts", "shots", "failed")}
    merged["metadata"] = {**scan["metadata"], "adaptive_point_added": True}
    return merged
