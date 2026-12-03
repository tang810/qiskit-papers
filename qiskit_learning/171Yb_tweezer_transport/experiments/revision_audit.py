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
assert len(list(tables.glob('*.tex')))>=8
paired=read('round2_paired_comparisons.json')
assert len(paired)==18
for pair in paired:
    for key in ['mean','q95','worst_sample','empirical_cvar95']:
        low,high=pair[key]['ci95']
        assert low<=high
        assert (pair[key]['conclusion']=='unresolved') == (low<=0<=high)
assert len(read('round2_curvature_diagnostics.json'))==32
cost=read('criterion_cost_benchmark.json')
assert cost['local_forward_trajectories']==14 and cost['scan_forward_trajectories']==154
assert len(cost['trials'])==3 and all(r['local_seconds']>0 and r['scan_seconds']>0 for r in cost['trials'])
assert (ROOT/'paper/iopjournal.cls').is_file()
predictions=read('holdout_predictions.json');holdouts=read('holdout_validation.json')
assert len(predictions)==len(holdouts)==3
prediction_sha=hashlib.sha256((REV/'holdout_predictions.json').read_bytes()).hexdigest()
for pred in predictions:
    assert not any(all(pred[k]==r[k] for k in ['scale','T','bw']) for r in phases)
    assert max(abs(d) for d in pred['local_depth_offsets'])<=.008
    assert all(r['audit']['feasible'] for r in pred['controls'])
    result=next(r for r in holdouts if all(r[k]==pred[k] for k in ['scale','T','bw']))
    assert result['prediction_file_sha256']==prediction_sha
    if result['direct_roots']:assert result['refinement'] is not None
assert all((ROOT/'results/figures'/f'main{i}_{suffix}.png').is_file() for i,suffix in
           [(2,'budget'),(3,'gaussian_regions'),(4,'criterion'),(5,'feasibility'),(6,'physical_scope')])
paths=sorted(p for p in REV.glob('*.json') if p.name!='acceptance_audit.json')
write('acceptance_audit.json',dict(status='passed',summary=s,
    checks=['36 tasks, 32 evaluated pairs and 15 crossing pairs',
            '60 distinct searches; every search at most 240 dynamics sweeps',
            'all 60 selected search outputs feasible with 64 paired test errors',
            'eight result tables and five new main figures present',
            '18 paired comparisons; zero-crossing intervals always marked unresolved',
            '32 coefficient pairs with sampled validity and sign-margin diagnostics'],
    prospective_tasks=read('holdout_summary.json'),
    sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))
print('Revision archive audit passed.')
