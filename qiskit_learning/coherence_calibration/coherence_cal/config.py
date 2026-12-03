from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import yaml


@dataclass(frozen=True)
class ExperimentConfig:
    shots_per_point: int
    rabi_times_us: tuple[float, ...]
    coherence_times_us: tuple[float, ...]


@dataclass(frozen=True)
class TruthConfig:
    rabi_frequency_mhz: float
    detuning_mhz: float
    t2star_us: float
    t2_echo_us: float
    contrast: float
    offset: float


@dataclass(frozen=True)
class QualityConfig:
    min_shots: int
    max_failed_fraction: float
    max_probability_out_of_range: int


@dataclass(frozen=True)
class Config:
    experiment: ExperimentConfig
    truth: TruthConfig
    quality: QualityConfig


def load_config(path: str | Path) -> Config:
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    exp = {**raw["experiment"], "rabi_times_us": tuple(raw["experiment"]["rabi_times_us"]),
           "coherence_times_us": tuple(raw["experiment"]["coherence_times_us"])}
    return Config(ExperimentConfig(**exp), TruthConfig(**raw["truth"]), QualityConfig(**raw["quality"]))
