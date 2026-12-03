from __future__ import annotations

import argparse
from pathlib import Path
import sys
import json
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from na_cal.config import load_config
from na_cal.pipeline import CalibrationPipeline, write_json_report
from na_cal.simulator import drift_campaign, lattice_points


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the synthetic-only calibration digital twin.")
    parser.add_argument("--frames", type=int, default=50)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--output", default=str(ROOT / "results"))
    args = parser.parse_args()
    output = Path(args.output); output.mkdir(parents=True, exist_ok=True)
    config = load_config(ROOT / "configs" / "nominal_8x8.yaml")
    campaign = drift_campaign(config, args.frames, args.seed)
    pipeline = CalibrationPipeline(config)
    records = [pipeline.analyze(image, f"sim-{truth['frame_id']:04d}") for image, truth in campaign]
    write_json_report(records, str(output / "calibration_report.json"))
    estimated = np.asarray([r["global_offset_px"] for r in records])
    truth = np.asarray([item[1]["offset_px"] for item in campaign])
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    axes[0].imshow(campaign[0][0], cmap="magma", origin="lower")
    points = lattice_points(config, config.array.nominal_center_px)
    axes[0].scatter(points[:, 0], points[:, 1], s=22, facecolors="none", edgecolors="cyan")
    axes[0].set_title("Synthetic fluorescence frame and nominal lattice")
    axes[1].plot(truth[:, 0], label="true x offset", color="black", linestyle="--")
    axes[1].plot(estimated[:, 0], label="estimated x offset")
    axes[1].axhline(config.thresholds.x_y_warning_px, color="orange", linestyle=":", label="warning threshold")
    axes[1].set(xlabel="frame", ylabel="offset (px)", title="Drift estimate (accepted frames only)")
    axes[1].legend(); axes[1].grid(alpha=.25); fig.tight_layout()
    fig.savefig(output / "calibration_summary.png", dpi=160)
    summary = {"frames": args.frames, "seed": args.seed, "accepted": sum(r["qc"]["status"] == "accepted" for r in records),
               "rejected": sum(r["qc"]["status"] == "rejected" for r in records),
               "final_recommendation": records[-1]["recommendation"], "synthetic_only": True,
               "hardware_control": "disabled"}
    (output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
