from __future__ import annotations
import argparse
from pathlib import Path
import sys, json
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from coherence_cal.config import load_config
from coherence_cal.models import coherence_model, rabi_model
from coherence_cal.pipeline import CoherenceCalibrationPipeline
from coherence_cal.simulator import simulate_scan


def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--seed", type=int, default=11); parser.add_argument("--output", default=str(ROOT / "results")); args = parser.parse_args()
    output = Path(args.output); output.mkdir(parents=True, exist_ok=True)
    config = load_config(ROOT / "configs" / "nominal.yaml"); pipeline = CoherenceCalibrationPipeline(config); rng = np.random.default_rng(args.seed)
    scans = {kind: simulate_scan(config, kind, rng) for kind in ("rabi", "ramsey", "echo")}
    reports = {kind: pipeline.analyze(scan) for kind, scan in scans.items()}
    (output / "calibration_report.json").write_text(json.dumps(reports, indent=2), encoding="utf-8")
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    for axis, (kind, scan) in zip(axes, scans.items()):
        t = np.asarray(scan["time_us"]); p = np.asarray(scan["excited_counts"]) / np.asarray(scan["shots"]); fit = reports[kind]["fit"]
        axis.errorbar(t, p, yerr=np.sqrt(np.maximum(p*(1-p)/np.asarray(scan["shots"]), 1e-6)), fmt="o", label="synthetic observations")
        grid = np.linspace(0, t.max(), 300)
        if kind == "rabi": y = rabi_model(grid, *(fit[key]["value"] for key in ("rabi_frequency_mhz", "contrast", "offset")))
        else: y = coherence_model(grid, *(fit[key]["value"] for key in ("detuning_mhz", "t2_us", "contrast", "offset")))
        axis.plot(grid, y, label="fit"); axis.set(title=kind.title(), xlabel="time (us)", ylabel="excited-state probability", ylim=(-.05, 1.05)); axis.grid(alpha=.25); axis.legend()
    fig.tight_layout(); fig.savefig(output / "coherence_summary.png", dpi=160)
    summary = {"seed": args.seed, "synthetic_only": True, "hardware_control": "disabled", "recommendations": {k: v["recommendation"] for k,v in reports.items()}}
    (output / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8"); print(json.dumps(summary, indent=2))

if __name__ == "__main__": main()
