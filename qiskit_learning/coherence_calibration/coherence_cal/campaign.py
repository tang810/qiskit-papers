from __future__ import annotations

import numpy as np

from .config import Config
from .pipeline import CoherenceCalibrationPipeline
from .sequence import compile_sequence
from .simulator import append_adaptive_point, simulate_scan


def run_rabi_campaign(config: Config, cycles: int, seed: int, drift_per_cycle: float = 0.004) -> list[dict]:
    """A prospective synthetic campaign with a frozen drift law and human-approved sequence proposals."""
    rng = np.random.default_rng(seed)
    pipeline = CoherenceCalibrationPipeline(config)
    ledger = []
    for cycle in range(cycles):
        true_frequency = config.truth.rabi_frequency_mhz * (1 + drift_per_cycle * cycle)
        fault = "failed_run" if cycle == cycles // 2 else None
        scan = simulate_scan(config, "rabi", rng, fault=fault, parameter_overrides={"rabi_frequency_mhz": true_frequency})
        initial_report = pipeline.analyze(scan)
        proposed = None if initial_report["next_measurement"] is None else compile_sequence("rabi", initial_report["next_measurement"]["time_us"])
        if proposed is not None:
            scan = append_adaptive_point(scan, config, initial_report["next_measurement"]["time_us"], rng,
                                         {"rabi_frequency_mhz": true_frequency})
        report = pipeline.analyze(scan)
        ledger.append({"cycle": cycle, "run_id": f"synthetic-rabi-{seed}-{cycle:03d}", "true_frequency_mhz": true_frequency,
                       "initial_report": initial_report, "report": report, "proposed_sequence": proposed,
                       "operator_approval": "simulated_approval_only" if proposed else "not_granted"})
    return ledger
