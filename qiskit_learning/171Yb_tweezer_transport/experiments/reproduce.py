"""Sequential full pilot reproduction. Fails if any subprocess fails."""
import subprocess,sys,shutil
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'results/raw/pilot_results.json').exists():
    archive=ROOT/'results/archive'/datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    shutil.copytree(ROOT/'results/raw',archive/'raw')
    shutil.copytree(ROOT/'validation',archive/'validation')
commands=[['-m','unittest','discover','-s','tests','-v'],['experiments/validate.py'],
          ['experiments/independent_integrator.py'],['experiments/pilot.py'],
          ['experiments/extended_checks.py'],['experiments/inverse_compensation.py'],
          ['experiments/holdout_gaussian.py'],['experiments/audit.py'],['experiments/report.py'],['experiments/finalize.py']]
for command in commands:
    subprocess.run([sys.executable,*command],cwd=ROOT,check=True)
