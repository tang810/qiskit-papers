from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
import numpy as np

from .config import Config


def lattice_points(config: Config, center: tuple[float, float], rotation_deg: float = 0.0, spacing: float | None = None) -> np.ndarray:
    """Return row-major (x, y) array-site locations."""
    a = config.array
    spacing = a.spacing_px if spacing is None else spacing
    x = (np.arange(a.cols) - (a.cols - 1) / 2) * spacing
    y = (np.arange(a.rows) - (a.rows - 1) / 2) * spacing
    xx, yy = np.meshgrid(x, y)
    theta = np.deg2rad(rotation_deg)
    rotation = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
    return np.column_stack([xx.ravel(), yy.ravel()]) @ rotation.T + np.asarray(center)


def render_frame(
    config: Config,
    rng: np.random.Generator,
    offset: tuple[float, float] = (0.0, 0.0),
    rotation_deg: float = 0.0,
    spacing_scale: float = 1.0,
    occupancy_probability: float = 0.92,
    fault: str | None = None,
) -> tuple[np.ndarray, dict]:
    """Render a noisy fluorescence image and return sealed simulator truth."""
    a, c = config.array, config.camera
    center = tuple(np.asarray(a.nominal_center_px) + np.asarray(offset))
    sigma = a.psf_sigma_px * (2.4 if fault == "defocus" else 1.0)
    amplitude = c.atom_amplitude * (0.25 if fault == "low_snr" else 1.0)
    background = c.background_counts * (5.0 if fault == "background_surge" else 1.0)
    points = lattice_points(config, center, rotation_deg, a.spacing_px * spacing_scale)
    occupied = rng.random(len(points)) < occupancy_probability
    grid_y, grid_x = np.mgrid[0:a.image_size_px, 0:a.image_size_px]
    image = np.full((a.image_size_px, a.image_size_px), background, dtype=float)
    image += 0.02 * background * (grid_x / a.image_size_px)
    for (x, y), present in zip(points, occupied):
        if present:
            image += amplitude * np.exp(-((grid_x - x) ** 2 + (grid_y - y) ** 2) / (2 * sigma**2))
    image = rng.poisson(np.clip(image, 0, None)).astype(float)
    image += rng.normal(0, c.read_noise_std, image.shape)
    if fault == "saturation":
        image *= 4.0
    image = np.clip(image, 0, c.saturation_counts)
    truth = {
        "offset_px": list(offset), "rotation_deg": rotation_deg, "spacing_px": a.spacing_px * spacing_scale,
        "occupied": occupied.astype(int).tolist(), "points_px": points.tolist(), "fault": fault,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(), "source": "synthetic_digital_twin",
    }
    return image, truth


def drift_campaign(config: Config, n_frames: int, seed: int, mode: str = "random_walk") -> list[tuple[np.ndarray, dict]]:
    rng = np.random.default_rng(seed)
    offset = np.zeros(2)
    frames = []
    for frame_id in range(n_frames):
        if mode == "linear":
            offset = np.array([0.06 * frame_id, -0.025 * frame_id])
        else:
            offset += rng.normal(0, 0.09, size=2)
        fault = {17: "low_snr", 29: "defocus", 41: "saturation"}.get(frame_id)
        image, truth = render_frame(config, rng, tuple(offset), rotation_deg=0.012 * frame_id, fault=fault)
        truth["frame_id"] = frame_id
        frames.append((image, truth))
    return frames
