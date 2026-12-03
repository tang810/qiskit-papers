from __future__ import annotations
import numpy as np


def rabi_model(t_us: np.ndarray, frequency_mhz: float, contrast: float, offset: float) -> np.ndarray:
    return offset + contrast * np.sin(np.pi * frequency_mhz * t_us) ** 2


def coherence_model(t_us: np.ndarray, detuning_mhz: float, t2_us: float, contrast: float, offset: float) -> np.ndarray:
    return offset + contrast * 0.5 * (1 + np.exp(-t_us / t2_us) * np.cos(2 * np.pi * detuning_mhz * t_us))
