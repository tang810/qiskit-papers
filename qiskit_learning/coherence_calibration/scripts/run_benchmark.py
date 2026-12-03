from __future__ import annotations
import argparse
from pathlib import Path
import sys, json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from coherence_cal.config import load_config
from coherence_cal.pipeline import CoherenceCalibrationPipeline
from coherence_cal.simulator import simulate_scan


def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--seeds", type=int, default=12); parser.add_argument("--output", default=str(ROOT / "results" / "benchmark.json")); args = parser.parse_args()
    config = load_config(ROOT / "configs" / "nominal.yaml"); rows = []
    for seed in range(args.seeds):
        rng = np.random.default_rng(seed); pipe = CoherenceCalibrationPipeline(config)
        for kind, key, truth in [("rabi", "rabi_frequency_mhz", config.truth.rabi_frequency_mhz), ("ramsey", "t2_us", config.truth.t2star_us), ("echo", "t2_us", config.truth.t2_echo_us)]:
            report = pipe.analyze(simulate_scan(config, kind, rng))
            rows.append({"seed": seed, "kind": kind, "parameter": key, "truth": truth, "estimate": report["fit"][key]["value"], "absolute_error": abs(report["fit"][key]["value"]-truth)})
    summary = {}
    for kind in ("rabi", "ramsey", "echo"):
        errors = [r["absolute_error"] for r in rows if r["kind"] == kind]
        summary[kind] = {"n_seeds": args.seeds, "mean_absolute_error": float(np.mean(errors)), "max_absolute_error": float(np.max(errors))}
    payload = {"synthetic_only": True, "rows": rows, "summary": summary}
    output = Path(args.output); output.parent.mkdir(parents=True, exist_ok=True); output.write_text(json.dumps(payload, indent=2), encoding="utf-8"); print(json.dumps(summary, indent=2))


if __name__ == "__main__": main()
