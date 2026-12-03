from __future__ import annotations

import numpy as np
from scipy.ndimage import map_coordinates

from .config import Config
from .simulator import lattice_points


def robust_background(image: np.ndarray) -> tuple[float, float]:
    median = float(np.median(image))
    mad_std = float(1.4826 * np.median(np.abs(image - median)))
    return median, max(mad_std, 1e-6)


def estimate_translation(image: np.ndarray, config: Config, search_radius: int = 4) -> tuple[float, float, float]:
    """Find offset maximizing aperture signal on a nominal lattice."""
    points = lattice_points(config, config.array.nominal_center_px)
    background, noise = robust_background(image)
    best = (-np.inf, 0.0, 0.0)
    # Sub-pixel grid search avoids quantising a slowly moving array to zero.
    offsets = np.arange(-search_radius, search_radius + 0.001, 0.25)

    aperture = np.array([(ox, oy) for ox in (-1, 0, 1) for oy in (-1, 0, 1)])

    for dx in offsets:
        for dy in offsets:
            sampled_points = (points + np.array([dx, dy]))[:, None, :] + aperture[None, :, :]
            xy = sampled_points.reshape(-1, 2)
            values = map_coordinates(image, [xy[:, 1], xy[:, 0]], order=1, mode="constant", cval=background)
            score = float(np.mean(values) - background)
            if score > best[0]:
                best = (score, float(dx), float(dy))
    return best[1], best[2], best[0] / noise


def estimate_geometry(image: np.ndarray, config: Config, offset: tuple[float, float]) -> tuple[float, float]:
    """Coarse local fit of rotation and uniform spacing scale after translation alignment."""
    background, _ = robust_background(image)
    aperture = np.array([(ox, oy) for ox in (-1, 0, 1) for oy in (-1, 0, 1)])
    center = tuple(np.asarray(config.array.nominal_center_px) + np.asarray(offset))
    best = (-np.inf, 0.0, 1.0)
    for rotation_deg in np.arange(-1.0, 1.001, 0.25):
        for scale in np.arange(0.98, 1.021, 0.01):
            points = lattice_points(config, center, rotation_deg, config.array.spacing_px * scale)
            xy = (points[:, None, :] + aperture[None, :, :]).reshape(-1, 2)
            score = float(np.mean(map_coordinates(image, [xy[:, 1], xy[:, 0]], order=1, mode="constant", cval=background)) - background)
            if score > best[0]:
                best = (score, float(rotation_deg), float(scale))
    return best[1], best[2]


def occupancy_from_lattice(image: np.ndarray, config: Config, offset: tuple[float, float], rotation_deg: float = 0.0,
                           spacing_scale: float = 1.0) -> list[dict]:
    points = lattice_points(config, tuple(np.asarray(config.array.nominal_center_px) + np.asarray(offset)), rotation_deg,
                            config.array.spacing_px * spacing_scale)
    background, noise = robust_background(image)
    values = []
    for site_id, (x, y) in enumerate(points):
        xi, yi = int(round(x)), int(round(y))
        value = float(image[yi - 1:yi + 2, xi - 1:xi + 2].mean() - background)
        values.append(value)
    values_array = np.asarray(values)
    # This is an analysis-side SNR threshold, not a simulator-amplitude threshold.
    # It remains valid if the simulated camera gain is changed.
    threshold = float(3.0 * noise)
    result = []
    for site_id, ((x, y), value) in enumerate(zip(points, values)):
        snr = value / noise
        probability = float(1 / (1 + np.exp(-(value - threshold) / max(noise, 1.0))))
        result.append({"site_id": site_id, "x_px": float(x), "y_px": float(y), "signal": value,
                       "snr": snr, "occupancy_probability": probability,
                       "occupied": bool(value >= threshold)})
    return result


def image_qc(image: np.ndarray, config: Config, lattice_snr: float) -> dict:
    background, noise = robust_background(image)
    saturation = float(np.mean(image >= config.camera.saturation_counts))
    reasons = []
    if saturation > config.thresholds.max_saturated_fraction:
        reasons.append("saturated_fraction_exceeds_limit")
    if lattice_snr < config.thresholds.min_snr:
        reasons.append("lattice_snr_below_limit")
    status = "rejected" if reasons else "accepted"
    return {"status": status, "background_counts": background, "noise_std": noise,
            "saturated_fraction": saturation, "lattice_snr": lattice_snr, "reasons": reasons}
