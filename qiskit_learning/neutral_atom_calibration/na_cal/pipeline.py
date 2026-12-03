from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
import numpy as np

from .analysis import estimate_translation, estimate_geometry, occupancy_from_lattice, image_qc
from .config import Config


@dataclass
class DriftState:
    mean: np.ndarray
    covariance: np.ndarray


class CalibrationPipeline:
    """Offline analysis only. It cannot issue a hardware command."""
    def __init__(self, config: Config):
        self.config = config
        self.state = DriftState(np.zeros(2), np.eye(2) * 0.1)

    def analyze(self, image: np.ndarray, run_id: str) -> dict:
        dx, dy, lattice_snr = estimate_translation(image, self.config)
        qc = image_qc(image, self.config, lattice_snr)
        observation = np.array([dx, dy])
        if qc["status"] == "accepted":
            predicted_cov = self.state.covariance + np.eye(2) * 0.02
            measurement_cov = np.eye(2) * max(0.05, 1 / max(lattice_snr, 1))
            gain = predicted_cov @ np.linalg.inv(predicted_cov + measurement_cov)
            self.state = DriftState(self.state.mean + gain @ (observation - self.state.mean),
                                    (np.eye(2) - gain) @ predicted_cov)
        rotation_deg, spacing_scale = estimate_geometry(image, self.config, tuple(self.state.mean))
        sites = occupancy_from_lattice(image, self.config, tuple(self.state.mean), rotation_deg, spacing_scale)
        occupancy = float(np.mean([site["occupied"] for site in sites]))
        magnitude = float(np.linalg.norm(self.state.mean))
        threshold = self.config.thresholds
        if qc["status"] == "rejected":
            recommendation, reasons = "data_reacquisition_recommended", qc["reasons"]
        elif magnitude >= threshold.x_y_critical_px:
            recommendation, reasons = "recalibration_recommended", ["position_drift_exceeds_critical_threshold"]
        elif (magnitude >= threshold.x_y_warning_px or occupancy < threshold.min_occupancy
              or abs(rotation_deg) >= threshold.rotation_warning_deg
              or abs(spacing_scale - 1.0) >= threshold.spacing_relative_warning):
            recommendation, reasons = "human_review_recommended", ["position_drift_or_occupancy_warning"]
        else:
            recommendation, reasons = "continue_monitoring", []
        return {
            "run_id": run_id, "source": "synthetic_digital_twin", "qc": qc,
            "global_offset_px": self.state.mean.round(4).tolist(),
            "global_offset_std_px": np.sqrt(np.diag(self.state.covariance)).round(4).tolist(),
            "rotation_deg": rotation_deg, "spacing_px": self.config.array.spacing_px * spacing_scale,
            "occupancy_mean": occupancy, "sites": sites, "recommendation": recommendation,
            "reasons": reasons, "input_sha256": sha256(image.tobytes()).hexdigest(),
            "hardware_control": "disabled",
        }


def write_json_report(records: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(records, handle, ensure_ascii=False, indent=2)
