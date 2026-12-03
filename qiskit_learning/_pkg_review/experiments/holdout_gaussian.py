"""Frozen, 128-scenario ground-state holdout; never used to tune controls."""
import sys,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np
from solver import grid,spectrum,translate,propagate
from hardware import execute

raw=ROOT/'results/raw';p=json.loads((raw/'physical_parameters.json').read_text());waves=np.load(raw/'waveforms.npz')
samples=np.loadtxt(raw/'holdout_scenarios.csv',delimiter=',',skiprows=1)
labels=['minimum_jerk','sta','nominal_gaussian','robust_gaussian']
t=waves['12.0_t'];dt=t[1]-t[0];x,k=grid(p['distance'],1024,24)
rows=[];start=time.perf_counter()
for i,(frequency,bmult,dfrac) in enumerate(samples):
    depth=p['depth']*frequency**2
    e,u=spectrum(x,k,depth,p['waist'],count=1)
    target=translate(u,k,p['distance'])[:,0]
    for label in labels:
        cmd=waves[f'12.0_{label}_cmd'];q=execute(t,cmd,2*bmult,12*dfrac)
        psi,diag=propagate(u,x,k,q,dt,depth,p['waist'])
        f=float(abs(target.conj()@psi[:,0])**2)
        rows.append(dict(index=i,strategy=label,frequency_ratio=frequency,bandwidth_multiplier=bmult,
                         delay_over_T=dfrac,fidelity=f,norm=diag['norm'][0],edge=diag['max_edge_population']))
    if (i+1)%16==0:
        (raw/'gaussian_holdout_128.json').write_text(json.dumps(rows,indent=2))
        print(f'{i+1}/128 scenarios, {time.perf_counter()-start:.1f}s',flush=True)
summary={}
for label in labels:
    er=np.array([1-r['fidelity'] for r in rows if r['strategy']==label])
    bootstrap=np.random.default_rng(912).choice(er,(4000,len(er)),replace=True).mean(axis=1)
    summary[label]=dict(count=len(er),mean_error=float(er.mean()),mean_error_ci95=np.quantile(bootstrap,[.025,.975]).tolist(),
                        empirical_tail10_mean=float(np.sort(er)[-13:].mean()),worst_sample_error=float(er.max()),
                        model='Gaussian ground state; independent uniform static scenarios',
                        limits='Conditional simulation-distribution statistics, not calibrated experimental risk or worst-case guarantee')
nom=np.array([1-r['fidelity'] for r in rows if r['strategy']=='nominal_gaussian'])
rob=np.array([1-r['fidelity'] for r in rows if r['strategy']=='robust_gaussian'])
delta=nom-rob;bootstrap=np.random.default_rng(913).choice(delta,(4000,len(delta)),replace=True).mean(axis=1)
summary['paired_nominal_minus_robust']=dict(mean=float(delta.mean()),ci95=np.quantile(bootstrap,[.025,.975]).tolist(),
                                           fraction_robust_better=float((delta>0).mean()))
(raw/'gaussian_holdout_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
