from __future__ import annotations
from hashlib import sha256
import json
from pathlib import Path
import numpy as np

from .surface_code import run_surface_code_experiment


def run_sweep(config_path: str | Path) -> dict:
    config_bytes = Path(config_path).read_bytes()
    config = json.loads(config_bytes)
    rows = []
    for distance in config["distances"]:
        for rate_index, rate in enumerate(config["physical_error_rates"]):
            result = run_surface_code_experiment(distance, rate, config["shots"], config["seed"] + distance * 100 + rate_index,
                                                 rounds=distance * config.get("rounds_factor", 1))
            rows.append(result.as_dict())
    return {"schema_version": 1, "source": "synthetic_stabilizer_circuit_simulation", "config_sha256": sha256(config_bytes).hexdigest(),
            "stim_version": __import__("stim").__version__, "pymatching_version": __import__("pymatching").__version__, "rows": rows,
            "limitations": ["Circuit-level depolarizing noise is a model, not a hardware characterization.",
                            "The sweep is a finite Monte Carlo benchmark and does not establish a threshold."]}
