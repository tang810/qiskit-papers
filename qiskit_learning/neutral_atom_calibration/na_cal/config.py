from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import yaml


@dataclass(frozen=True)
class ArrayConfig:
    rows: int
    cols: int
    image_size_px: int
    spacing_px: float
    psf_sigma_px: float
    nominal_center_px: tuple[float, float]


@dataclass(frozen=True)
class CameraConfig:
    background_counts: float
    read_noise_std: float
    atom_amplitude: float
    saturation_counts: float


@dataclass(frozen=True)
class Thresholds:
    x_y_warning_px: float
    x_y_critical_px: float
    rotation_warning_deg: float
    rotation_critical_deg: float
    spacing_relative_warning: float
    min_occupancy: float
    min_snr: float
    max_saturated_fraction: float


@dataclass(frozen=True)
class Config:
    array: ArrayConfig
    camera: CameraConfig
    thresholds: Thresholds


def load_config(path: str | Path) -> Config:
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    return Config(
        array=ArrayConfig(**{**raw["array"], "nominal_center_px": tuple(raw["array"]["nominal_center_px"])}),
        camera=CameraConfig(**raw["camera"]),
        thresholds=Thresholds(**raw["thresholds"]),
    )
