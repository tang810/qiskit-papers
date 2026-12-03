"""Run the current revision; default resumes archived numerical checkpoints.

--fresh archives current revision results before recomputing. Frozen baseline
inputs in results/boundary_study and configs are deliberately preserved.
"""
import argparse
from pathlib import Path
import subprocess
import sys
import os, shutil, tempfile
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
if args.check_only:
    sys.path.insert(0, str(root/'experiments'))
    from release_integrity import verify
    verify(root)
    # Run even legacy audits in a disposable copy: no archived byte is rewritten.
    with tempfile.TemporaryDirectory(prefix='tweezer_check_') as directory:
        isolated = Path(directory)/'record'
        shutil.copytree(root, isolated, ignore=shutil.ignore_patterns(
            '__pycache__', '.git', '.venv', 'typeset_checks', 'revision_history',
            'major_revision_archive_*', '*.zip', '*.pdf', '*.log', '*.aux', '*.pyc'))
        environment = dict(os.environ, TWEEZER_ISOLATED_CHECK='1', PYTHONDONTWRITEBYTECODE='1')
        for argv in [('-m','unittest','discover','-s','tests'), ('experiments/revision_audit.py',)]:
            subprocess.run([sys.executable, '-B', *argv], cwd=isolated, env=environment, check=True)
    print('Read-only check passed in a disposable copy; archived files were not rewritten.')
    raise SystemExit(0)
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
                 'revision_validation', 'revision_figures', 'revision_manuscript',
                 'revision_round2', 'revision_round2_text', 'revision_holdout',
                 'revision_holdout_report', 'revision_round2', 'revision_round3_text',
                 'revision_cost_benchmark', 'revision_round4_text',
                 'revision_round5_text', 'revision_round6_text', 'revision_round7_text', 'revision_round8_text', 'revision_round9_text', 'revision_round10_text', 'revision_round11_qst_style', 'revision_round12_literature', 'revision_submission_figures']:
        run(f'experiments/{name}.py')
    run('-m','unittest','discover','-s','tests','-p','test_manuscript_generation.py')
run('experiments/revision_audit.py')
print('Completed. Compile paper/manuscript.tex and paper/supplement.tex with the document editor.')
