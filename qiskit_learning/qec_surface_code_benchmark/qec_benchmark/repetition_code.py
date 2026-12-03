from __future__ import annotations
import numpy as np


def majority_decode(bits: np.ndarray) -> np.ndarray:
    """Classical decoder for the three-qubit bit-flip repetition code."""
    values = np.asarray(bits, dtype=np.uint8)
    if values.shape[-1] != 3:
        raise ValueError("expected final axis of length 3")
    return (values.sum(axis=-1) >= 2).astype(np.uint8)


def simulate_repetition_code(physical_error_rate: float, shots: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    errors = rng.random((shots, 3)) < physical_error_rate
    decoded = majority_decode(errors)
    return {"physical_error_rate": physical_error_rate, "shots": shots, "logical_failures": int(decoded.sum()),
            "logical_error_rate": float(decoded.mean())}
