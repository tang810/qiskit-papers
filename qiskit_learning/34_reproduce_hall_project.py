"""Run the Hall active-learning research artifact end to end.

This orchestrator invokes only local analysis scripts and records hashes of
their outputs.  It never contacts laboratory hardware or presents synthetic
results as experimental measurements.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="Reproduce the Hall active-learning numerical research artifact.")
    parser.add_argument("--quick", action="store_true", help="use five seeds where a multi-seed benchmark is run")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    required = root / "data" / "zenodo_7485725" / "FigS10" / "FigS10.csv"
    if not required.exists():
        raise FileNotFoundError("public Zenodo data missing; see REPRODUCIBILITY.md")
    seeds = "5" if args.quick else "20"
    commands = [
        ["21_prepare_zenodo_hall_data.py"], ["22_prepare_zenodo_fig2_timecourse.py"],
        ["23_exact_ladder_active_learning.py"], ["24_dmrg_s10_active_learning.py"],
        ["25_dmrg_s10_multi_seed_benchmark.py", "--seeds", seeds, "--tube-average", "20"],
        ["25_dmrg_s10_multi_seed_benchmark.py", "--seeds", seeds, "--tube-average", "25"],
        ["25_dmrg_s10_multi_seed_benchmark.py", "--seeds", seeds, "--tube-average", "30"],
        ["28_dmrg_s10_plateau_benchmark.py", "--seeds", seeds, "--posterior-samples", "400"],
        ["32_synthetic_prospective_cost_benchmark.py", "--seeds", seeds],
        ["33_synthetic_cost_sensitivity.py", "--seeds", "5" if args.quick else "10"],
        ["35_run_physics_research_audit.py"],
        ["-m", "unittest", "discover", "-s", "tests", "-v"],
    ]
    for command in commands:
        print("+", sys.executable, *command, flush=True)
        subprocess.run([sys.executable, "-W", "error", *command], cwd=root, check=True)
    outputs = sorted((root / "results").glob("hall_*.json"))
    manifest = {"created_at_utc": datetime.now(timezone.utc).isoformat(), "mode": "quick" if args.quick else "full",
                "python": sys.version, "public_data_sha256": sha256(root / "data" / "zenodo_7485725_datasets.zip"),
                "result_json_sha256": {str(path.relative_to(root)): sha256(path) for path in outputs},
                "warning": "This manifest attests to local numerical/synthetic reproduction only; it is not a laboratory campaign record."}
    destination = root / "results" / "hall_reproduction_manifest.json"
    destination.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
