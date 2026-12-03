"""Reproduce public-evidence extension without executing downloaded third-party code."""
from pathlib import Path
import sys,subprocess,urllib.request,hashlib
ROOT=Path(__file__).resolve().parents[1]
archive=ROOT/'results/boundary_study/literature/Pagano2024_data_transport.zip'
archive.parent.mkdir(parents=True,exist_ok=True)
if not archive.exists():
    urllib.request.urlretrieve('https://zenodo.org/api/records/12526758/files/data_transport.zip/content',archive)
if hashlib.md5(archive.read_bytes()).hexdigest()!='a31c7f926305411562f85e32b32e4ac0':raise SystemExit('Author archive checksum mismatch')
commands=[['-m','unittest','discover','-s','tests','-v'],['experiments/run_boundary_study.py'],
          ['experiments/refine_frontier.py'],['experiments/continuous_control_audit.py'],['experiments/theoretical_bounds.py'],['experiments/switch_criterion.py'],
          ['experiments/verify_switch.py'],['experiments/fair_comparison.py'],['experiments/reproduce_nearest.py'],
          ['experiments/author_grid_replay.py'],['experiments/reproduce_wang_reference.py'],
          ['experiments/distance_temperature.py'],['experiments/audit_boundary_study.py'],['experiments/report_boundary_study.py']]
for command in commands:subprocess.run([sys.executable,*command],cwd=ROOT,check=True)
