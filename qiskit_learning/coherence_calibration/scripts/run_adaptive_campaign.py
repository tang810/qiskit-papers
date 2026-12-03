from __future__ import annotations
import argparse
from pathlib import Path
import sys, json
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from coherence_cal.campaign import run_rabi_campaign
from coherence_cal.config import load_config


def main():
    parser = argparse.ArgumentParser(description="Run a frozen-drift, synthetic-only prospective Rabi calibration campaign.")
    parser.add_argument("--cycles", type=int, default=12); parser.add_argument("--seed", type=int, default=23); parser.add_argument("--drift-per-cycle", type=float, default=.004)
    parser.add_argument("--output", default=str(ROOT / "results")); args = parser.parse_args()
    output = Path(args.output); output.mkdir(parents=True, exist_ok=True)
    ledger = run_rabi_campaign(load_config(ROOT / "configs" / "nominal.yaml"), args.cycles, args.seed, args.drift_per_cycle)
    (output / "adaptive_campaign_ledger.json").write_text(json.dumps(ledger, indent=2), encoding="utf-8")
    accepted = [row for row in ledger if row["report"]["fit"] is not None]
    fig, axis = plt.subplots(figsize=(8, 4.5))
    axis.plot([row["cycle"] for row in ledger], [row["true_frequency_mhz"] for row in ledger], "k--", label="sealed synthetic truth")
    axis.errorbar([row["cycle"] for row in accepted], [row["report"]["fit"]["rabi_frequency_mhz"]["value"] for row in accepted],
                  yerr=[row["report"]["fit"]["rabi_frequency_mhz"]["std"] for row in accepted], fmt="o", label="accepted-run estimate")
    rejected = [row["cycle"] for row in ledger if row["report"]["fit"] is None]
    if rejected: axis.scatter(rejected, [ledger[index]["true_frequency_mhz"] for index in rejected], marker="x", color="red", label="rejected run")
    axis.set(xlabel="calibration cycle", ylabel="Rabi frequency (MHz)", title="Frozen-drift prospective simulation (synthetic only)"); axis.grid(alpha=.25); axis.legend(); fig.tight_layout()
    fig.savefig(output / "adaptive_campaign.png", dpi=160)
    summary = {"cycles": args.cycles, "accepted_runs": len(accepted), "rejected_runs": len(ledger)-len(accepted), "synthetic_only": True,
               "hardware_control": "disabled", "sequence_execution": "not_authorized"}
    (output / "adaptive_campaign_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8"); print(json.dumps(summary, indent=2))


if __name__ == "__main__": main()
