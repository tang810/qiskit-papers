"""Run the current revision; default resumes archived numerical checkpoints.

--fresh archives current revision results before recomputing. Frozen baseline
inputs in results/boundary_study and configs are deliberately preserved.
"""
import argparse
from pathlib import Path
import subprocess
import sys
from datetime import datetime

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--fresh', action='store_true')
parser.add_argument('--check-only', action='store_true')
args = parser.parse_args()
required = ['results/boundary_study/frontier_runs.json', 'configs/frozen_switch_controls.json']
for name in required:
    if not (root/name).is_file():
        raise SystemExit(f'Missing frozen input: {name}; restore the supplied research package first.')
revision = root/'results/major_revision'
if args.fresh and not args.check_only and revision.exists():
    resolved = revision.resolve()
    assert resolved.parent == (root/'results').resolve() and resolved.name == 'major_revision'
    revision.rename(resolved.with_name('major_revision_archive_'+datetime.now().strftime('%Y%m%d_%H%M%S')))
def run(*argv):
    subprocess.run([sys.executable, *argv], cwd=root, check=True)
run('-m', 'unittest', 'discover', '-s', 'tests')
if not args.check_only:
    for name in ['revision_phase_map', 'revision_phase_verify', 'revision_budget',
                 'revision_validation', 'revision_figures', 'revision_manuscript']:
        run(f'experiments/{name}.py')
run('experiments/revision_audit.py')
print('Completed. Compile paper/manuscript.tex and paper/supplement.tex with the document editor.')
