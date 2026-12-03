"""Independent thermal, actuator and optimizer checks after pilot; diagnostic scope."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'experiments'))
import numpy as np
from pilot import quantum_eval,parameters
from controls import command
from hardware import execute,audit
from solver import harmonic_exact
from optimization import optimize

p=parameters();raw=ROOT/'results/raw';waves=dict(np.load(raw/'waveforms.npz'))
results=json.loads((raw/'pilot_results.json').read_text());logs=json.loads((raw/'optimization_logs.json').read_text())
# Retain failed dense-grid feasibility result as evidence, not delete or silently relabel it.
failed=[r for r in results if not r['audit']['feasible']]
rejected_path=ROOT/'validation/rejected_runs.json'
previous=json.loads(rejected_path.read_text()) if rejected_path.exists() else []
rejected_path.write_text(json.dumps(previous+[r for r in failed if r not in previous],indent=2))
for r in failed:
    if r['strategy']!='robust_harmonic':continue
    T=r['duration'];c,log=optimize(T,p['distance'],robust=True)
    t=waves[f'{T}_t'];cmd=command(t,T,p['distance'],c)
    waves[f'{T}_robust_harmonic_cmd']=cmd;waves[f'{T}_robust_harmonic_coeff']=c
    q=execute(t,cmd,2.);ne,f=harmonic_exact(q,t[1]-t[0],destination=p['distance'])
    samples=np.loadtxt(raw/'holdout_scenarios.csv',delimiter=',',skiprows=1)
    errors=np.array([1-harmonic_exact(execute(t,cmd,2*bm,T*d),t[1]-t[0],w,p['distance'])[1] for w,bm,d in samples])
    boot=np.random.default_rng(901).choice(errors,(2000,len(errors)),replace=True).mean(axis=1)
    r.update(audit=audit(t,cmd,p['distance'],T),harmonic_excitation=ne,harmonic_fidelity=f,
             gaussian=quantum_eval(t,cmd,p),holdout_mean_error=float(errors.mean()),
             holdout_mean_error_ci95=np.quantile(boot,[.025,.975]).tolist(),
             holdout_tail10_mean=float(np.sort(errors)[-13:].mean()),worst_sample_error=float(errors.max()),
             rerun_reason='Original collocation candidate slightly violated dense-grid acceleration check; 0.1 percent safety margin added.')
    logs.append(dict(duration=T,strategy='robust_harmonic_corrected',coeff=c.tolist(),**log))
(raw/'pilot_results.json').write_text(json.dumps(results,indent=2))
(raw/'optimization_logs.json').write_text(json.dumps(logs,indent=2));np.savez(raw/'waveforms.npz',**waves)
checks=[]
t=waves['12.0_t']
for label in ['minimum_jerk','sta','nominal_gaussian','robust_gaussian']:
    cmd=waves[f'12.0_{label}_cmd']
    for ns in [8,16]:
        out=quantum_eval(t,cmd,p,nstates=ns)
        checks.append(dict(strategy=label,initial_states=ns,**out))
(ROOT/'validation/thermal_truncation.json').write_text(json.dumps(checks,indent=2))
# Digital hold, quantization and delay isolated using the same waveform; no device claim.
sens=[]
for label in ['minimum_jerk','sta','nominal_gaussian','robust_gaussian']:
    cmd=waves[f'12.0_{label}_cmd']
    for name,bw,delay,sp,dq in [('nominal',2,0,0,0),('delay',2,.12,0,0),('sampling',2,0,.12,0),
                                  ('quantization',2,0,0,.01*p['waist']),('combined',1.6,.12,.12,.01*p['waist'])]:
        q=execute(t,cmd,bw,delay,sp,dq)
        ne,f=harmonic_exact(q,t[1]-t[0],destination=p['distance'])
        sens.append(dict(strategy=label,scenario=name,harmonic_fidelity=f,excitation=ne,
                         endpoint_lag=float(p['distance']-q[-1]),actual_audit=audit(t[:-1]+(t[1]-t[0])/2,q,p['distance'],12)))
(raw/'hardware_ablation.json').write_text(json.dumps(sens,indent=2))
# Repeat Gaussian optimizer from a distinct feasible seed at the pilot point.
from pilot import refine_gaussian
for robust in [False,True]:
    label='robust_gaussian' if robust else 'nominal_gaussian'
    c,log=refine_gaussian(12,p,np.zeros(6),robust=robust,maxiter=25)
    logs.append(dict(duration=12,strategy=label+'_independent_start',coeff=c.tolist(),**log))
    (raw/'optimization_logs.json').write_text(json.dumps(logs,indent=2))
print(json.dumps(dict(rejected_runs=len(failed),thermal_checks=len(checks),hardware_checks=len(sens),all_current_command_audits_pass=all(r['audit']['feasible'] for r in results))))
