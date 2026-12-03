"""Check completeness and explicit resource accounting of archived revision data."""
from revision_core import *
import hashlib
def read(name):
    return json.loads((REV/name).read_text(encoding='utf-8'))
s=read('summary.json'); runs=read('budget_runs.json'); phases=read('phase_risks.json')
assert s['parameter_tasks']==36 and s['evaluated_pairs']==32 and s['crossing_pairs']==15
assert len(phases)==36 and len(runs)==60
assert all(r['propagation_sweeps']<=240 for r in runs)
assert all(r['audit']['feasible'] and len(r['test_errors'])==64 for r in runs)
assert len({(r['duration'],r['family'],r['robust'],r['seed']) for r in runs})==60
for r in runs:
    assert all(p['sweeps']<=240 for p in r['trace'])
    for value in tail_statistics(r['test_errors']).values():
        assert np.isfinite(value)
tables=ROOT/'paper/revision_tables'
assert len(list(tables.glob('*.tex')))==5
assert all((ROOT/'results/figures'/f'main{i}_{suffix}.png').is_file() for i,suffix in
           [(2,'budget'),(3,'gaussian_regions'),(4,'criterion'),(5,'feasibility'),(6,'physical_scope')])
paths=sorted(p for p in REV.glob('*.json') if p.name!='acceptance_audit.json')
write('acceptance_audit.json',dict(status='passed',summary=s,
    checks=['36 tasks, 32 evaluated pairs and 15 crossing pairs',
            '60 distinct searches; every search at most 240 dynamics sweeps',
            'all 60 selected search outputs feasible with 64 paired test errors',
            'five result tables and five new main figures present'],
    sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))
print('Revision archive audit passed.')
