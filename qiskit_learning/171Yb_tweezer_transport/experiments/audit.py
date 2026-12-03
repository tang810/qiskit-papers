"""Repropagate worst sampled controls at higher resolution and audit output integrity."""
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np
from solver import grid,spectrum,translate,propagate
from hardware import execute,audit

raw=ROOT/'results/raw';p=json.loads((raw/'physical_parameters.json').read_text());waves=np.load(raw/'waveforms.npz')
rows=json.loads((raw/'gaussian_holdout_128.json').read_text());checks=[]
for label in ['minimum_jerk','sta','nominal_gaussian','robust_gaussian']:
    worst=min((r for r in rows if r['strategy']==label),key=lambda r:r['fidelity'])
    t=np.linspace(0,12,4801);cmd=np.interp(t,waves['12.0_t'],waves[f'12.0_{label}_cmd'])
    x,k=grid(p['distance'],2048,32);D=p['depth']*worst['frequency_ratio']**2
    e,u=spectrum(x,k,D,p['waist'],count=1);target=translate(u,k,p['distance'])[:,0]
    path=execute(t,cmd,2*worst['bandwidth_multiplier'],12*worst['delay_over_T'])
    psi,diag=propagate(u,x,k,path,t[1]-t[0],D,p['waist'])
    f=float(abs(target.conj()@psi[:,0])**2)
    checks.append(dict(strategy=label,index=worst['index'],original_fidelity=worst['fidelity'],refined_fidelity=f,
                       difference=abs(f-worst['fidelity']),**diag))
(ROOT/'validation/worst_holdout_convergence.json').write_text(json.dumps(checks,indent=2))
failures=[]
if len(rows)!=512:failures.append('Expected 4x128 Gaussian holdout rows')
for label in ['minimum_jerk','sta','nominal_gaussian','robust_gaussian']:
    subset=[r for r in rows if r['strategy']==label]
    if len({r['index'] for r in subset})!=128:failures.append('Incomplete or duplicate scenarios: '+label)
    if not all(np.isfinite(r['fidelity']) and -1e-10<=r['fidelity']<=1+1e-10 for r in subset):failures.append('Probability violation')
    if max(abs(r['norm']-1) for r in subset)>1e-9:failures.append('Norm error')
if max(r['difference'] for r in checks)>3e-6:failures.append('Worst sampled fidelity convergence failed')
pilot=json.loads((raw/'pilot_results.json').read_text())
if not all(r['audit']['feasible'] for r in pilot):failures.append('Current control infeasible')
result=dict(passed=not failures,failures=failures,gaussian_test_rows=len(rows),
            max_worst_sample_refinement_error=max(r['difference'] for r in checks),
            scope='Pilot integrity checks only; not scientific novelty/whole checklist acceptance')
(ROOT/'validation/final_audit.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if failures:raise SystemExit(1)
