"""Acceptance audit for the explicitly scoped public-evidence extension."""
from boundary_core import *

def load(name):return json.loads((OUT/name).read_text())
fail=[]
frontier=load('frontier_runs.json');extra=load('frontier_refined_runs.json');fair=load('fair_comparison.json')
if len(frontier)!=96:fail.append('Expected 96 primary local searches')
if len(extra)!=12:fail.append('Expected 12 refined duration points')
if len(fair)!=24:fail.append('Expected 24 matched comparison entries')
for r in frontier+extra:
    if not np.isfinite(r['nominal_refined']['fidelity']):fail.append('Non-finite frontier probability')
if not all(r['all_enclosed'] for r in load('continuous_control_audit.json')):fail.append('Polynomial control audit failed')
if not all(r['audit']['feasible'] for r in fair):fail.append('Matched adapter violates common sampled constraints')
for setting in [(8.,2.),(12.,2.),(12.,1.),(16.,2.)]:
    entries=[r for r in fair if (r['duration'],r['bandwidth'])==setting]
    if len(entries)!=6:fail.append('Incomplete fair comparison setting')
    if not all(r['test_scenarios']==entries[0]['test_scenarios'] for r in entries):fail.append('Unpaired test scenarios')
v=load('switch_independent_validation.json')
if v['root_relative_change']>1e-3:fail.append('Crossover not numerically stable')
curve=v['comparison']
if not (curve[0]['nominal_risk']<curve[0]['robust_risk'] and curve[-1]['nominal_risk']>curve[-1]['robust_risk']):fail.append('No independently verified strategy reversal')
if max(r['absolute_error_change'] for r in load('frontier_grid_verification.json'))>2e-6:fail.append('Frontier refinement error too large')
legacy=load('literature_repropagation.json')
replay_pass=all(r['absolute_difference']<max(1e-5,.1*r['author_error']) for r in legacy if r['n']==4096)
report=dict(public_scope_audit_passed=not fail,failures=fail,primary_searches=len(frontier),refined_points=len(extra),comparison_entries=len(fair),
            verified_uniform_crossover=v['uniform_sigma_refined'],
            author_2024_full_reproduction_passed=replay_pass,
            author_2024_status='UNRESOLVED: source login required; public archive replay discrepancies preserved',
            scope='User-authorized public verifiable work; no first-priority or global-optimality acceptance inferred')
save('final_acceptance_audit.json',report);print(json.dumps(report,indent=2))
if fail:raise SystemExit(1)
