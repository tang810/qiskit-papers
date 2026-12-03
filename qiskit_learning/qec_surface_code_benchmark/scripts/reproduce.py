from __future__ import annotations
import argparse
from pathlib import Path
import sys, json
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from qec_benchmark.benchmark import run_sweep
from qec_benchmark.repetition_code import simulate_repetition_code


def main():
    parser = argparse.ArgumentParser(description="Run the surface-code decoder benchmark.")
    parser.add_argument("--config", default=str(ROOT / "configs" / "phenomenological_sweep.json")); parser.add_argument("--output", default=str(ROOT / "results")); args = parser.parse_args()
    output = Path(args.output); output.mkdir(parents=True, exist_ok=True)
    payload = run_sweep(args.config)
    payload["repetition_code_reference"] = [simulate_repetition_code(rate, 100000, 20 + index) for index, rate in enumerate([.001, .01, .03])]
    (output / "surface_code_benchmark.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    figure, axis = plt.subplots(figsize=(8, 5))
    for distance in sorted({row["distance"] for row in payload["rows"]}):
        rows = [row for row in payload["rows"] if row["distance"] == distance]
        display_rate = [max(row["logical_error_rate"], row["logical_error_95_upper_bound"]) for row in rows]
        axis.errorbar([row["physical_error_rate"] for row in rows], display_rate,
                      yerr=[row["logical_error_standard_error"] for row in rows], marker="o", capsize=3, label=f"MWPM, d={distance}")
    axis.plot([row["physical_error_rate"] for row in payload["rows"] if row["distance"] == 3],
              [row["raw_logical_error_rate"] for row in payload["rows"] if row["distance"] == 3], "--", color="gray", label="raw observable flip, d=3")
    axis.set(xscale="log", yscale="log", xlabel="circuit noise probability p", ylabel="logical error rate", title="Rotated surface-code decoder benchmark (simulation; zero failures shown as 95% upper bound)")
    axis.grid(alpha=.25, which="both"); axis.legend(); figure.tight_layout(); figure.savefig(output / "surface_code_logical_error_rate.png", dpi=160)
    print(json.dumps({"rows": len(payload["rows"]), "result": str(output / "surface_code_benchmark.json"), "synthetic_only": True}, indent=2))


if __name__ == "__main__": main()
