"""Evaluate the pipeline against sealed simulator truth. Not used by analysis."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from na_cal.config import load_config
from na_cal.pipeline import CalibrationPipeline
from na_cal.simulator import render_frame


def metrics(config, seed: int, offset, fault=None, n_frames: int = 15) -> dict:
    rng = np.random.default_rng(seed)
    pipeline = CalibrationPipeline(config)
    estimates, truths, predicted, labels, rejected = [], [], [], [], 0
    for frame in range(n_frames):
        image, truth = render_frame(config, rng, offset=offset, fault=fault)
        report = pipeline.analyze(image, f"benchmark-{seed}-{frame}")
        rejected += report["qc"]["status"] == "rejected"
        if report["qc"]["status"] == "accepted":
            estimates.append(report["global_offset_px"])
            truths.append(truth["offset_px"])
            predicted.extend(site["occupied"] for site in report["sites"])
            labels.extend(bool(v) for v in truth["occupied"])
    if estimates:
        rmse = float(np.sqrt(np.mean((np.asarray(estimates) - np.asarray(truths)) ** 2)))
        predicted, labels = np.asarray(predicted), np.asarray(labels)
        tp = int(np.sum(predicted & labels)); fp = int(np.sum(predicted & ~labels)); fn = int(np.sum(~predicted & labels))
        f1 = float(2 * tp / max(2 * tp + fp + fn, 1))
    else:
        rmse, f1 = None, None
    return {"offset_px": list(offset), "fault": fault, "frames": n_frames, "accepted_frames": n_frames - rejected,
            "rejected_frames": rejected, "translation_rmse_px": rmse, "occupancy_f1": f1}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(ROOT / "results" / "benchmark.json"))
    args = parser.parse_args()
    config = load_config(ROOT / "configs" / "nominal_8x8.yaml")
    cases = {
        "nominal": ((0.0, 0.0), None), "translated": ((1.0, -1.0), None),
        "low_snr": ((0.0, 0.0), "low_snr"), "defocus": ((0.0, 0.0), "defocus"),
        "saturation": ((0.0, 0.0), "saturation"),
    }
    output = {name: metrics(config, 100 + index, *case) for index, (name, case) in enumerate(cases.items())}
    path = Path(args.output); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
