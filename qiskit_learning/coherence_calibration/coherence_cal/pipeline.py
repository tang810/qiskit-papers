from __future__ import annotations
from hashlib import sha256
import json
import numpy as np
from scipy.optimize import curve_fit

from .config import Config
from .models import coherence_model, rabi_model


class CoherenceCalibrationPipeline:
    """Offline calibration analysis. It issues no pulse, camera, or laser command."""
    def __init__(self, config: Config):
        self.config = config

    def _quality_check(self, scan: dict) -> dict:
        shots = np.asarray(scan["shots"]); failed = np.asarray(scan["failed"], dtype=bool)
        reasons = []
        if np.any(shots < self.config.quality.min_shots): reasons.append("shots_below_minimum")
        if failed.mean() > self.config.quality.max_failed_fraction: reasons.append("failed_fraction_exceeds_limit")
        return {"status": "rejected" if reasons else "accepted", "failed_fraction": float(failed.mean()),
                "min_shots": int(shots.min()), "reasons": reasons}

    def analyze(self, scan: dict) -> dict:
        qc = self._quality_check(scan)
        raw = json.dumps({k: v for k, v in scan.items() if k != "truth"}, sort_keys=True).encode()
        base = {"kind": scan["metadata"]["kind"], "source": scan["metadata"]["source"], "qc": qc,
                "input_sha256": sha256(raw).hexdigest(), "hardware_control": "disabled"}
        if qc["status"] == "rejected":
            return {**base, "recommendation": "data_reacquisition_recommended", "fit": None, "next_measurement": None}
        time = np.asarray(scan["time_us"], dtype=float); shots = np.asarray(scan["shots"], dtype=float)
        probability = np.asarray(scan["excited_counts"], dtype=float) / shots
        sigma = np.maximum(np.sqrt(np.clip(probability * (1 - probability) / shots, 1e-6, None)), 1 / (2 * np.sqrt(shots)))
        kind = base["kind"]
        if kind == "rabi":
            params, cov = curve_fit(rabi_model, time, probability, p0=[0.08, .8, .05], bounds=([.001, .1, 0], [.5, 1, .4]), sigma=sigma, absolute_sigma=True, maxfev=30000)
            names = ["rabi_frequency_mhz", "contrast", "offset"]
            model = rabi_model
        else:
            params, cov = curve_fit(coherence_model, time, probability, p0=[.018, 90, .8, .05], bounds=([.0001, 5, .1, 0], [.2, 1000, 1, .4]), sigma=sigma, absolute_sigma=True, maxfev=50000)
            names = ["detuning_mhz", "t2_us", "contrast", "offset"]
            model = coherence_model
        predicted = model(time, *params)
        reduced_chi2 = float(np.mean(((probability - predicted) / sigma) ** 2))
        candidate_times = np.linspace(0, 240 if kind != "rabi" else 40, 161)
        # Local predictive variance from the fitted covariance: a simple Fisher-style design rule.
        gradients = []
        for candidate in candidate_times:
            grad = []
            for index, value in enumerate(params):
                delta = max(abs(value) * 1e-4, 1e-6)
                hi, lo = params.copy(), params.copy(); hi[index] += delta; lo[index] -= delta
                grad.append((model(np.array([candidate]), *hi)[0] - model(np.array([candidate]), *lo)[0]) / (2 * delta))
            gradients.append(np.asarray(grad))
        scores = np.asarray([g @ cov @ g for g in gradients])
        next_time = float(candidate_times[int(np.argmax(scores))])
        fit = {name: {"value": float(value), "std": float(np.sqrt(max(cov[i, i], 0)))} for i, (name, value) in enumerate(zip(names, params))}
        recommendation = "human_review_recommended" if reduced_chi2 > 3 else "continue_calibration"
        return {**base, "recommendation": recommendation, "fit": fit, "reduced_chi2": reduced_chi2,
                "next_measurement": {"time_us": next_time, "reason": "maximum local predictive variance", "requires_human_approval": True}}
