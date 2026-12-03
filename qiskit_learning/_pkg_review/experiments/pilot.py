"""Small diagnostic pilot, not the checklist's large performance sweep."""
import sys,json,time,platform,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np
import scipy
from scipy.constants import h,hbar,k as kb,atomic_mass
from scipy.optimize import minimize,LinearConstraint
from controls import command,trajectory,basis
from hardware import execute,audit
from optimization import optimize
from solver import grid,spectrum,translate,propagate,metrics,thermal_weights,harmonic_exact

def parameters():
    mass=170.9363302*atomic_mass;U=h*1.94e6;w=.7e-6
    omega=np.sqrt(4*U/(mass*w*w));a=np.sqrt(hbar/(mass*omega))
    return dict(mass_kg=mass,U_J=U,waist_m=w,omega_rad_s=omega,a0_m=a,
                depth=U/(hbar*omega),waist=w/a,distance=w/a,thermal_temperature=kb*2e-6/(hbar*omega))

def quantum_eval(t,cmd,p,n=1024,margin=24,depth_ratio=1.,bandwidth=2.,delay=0.,nstates=1):
    x,k=grid(p['distance'],n,margin)
    # Compute all physically negative-energy eigenstates, not just low-energy truncation.
    count=min(n-2,int(2*p['depth']*1.5)+20)
    e,u=spectrum(x,k,p['depth']*depth_ratio,p['waist'],count=count)
    bound=e<0;e=e[bound];u=u[:,bound]
    target=translate(u,k,p['distance'])
    weights=thermal_weights(e,p['thermal_temperature'])
    coverage=float(weights[:nstates].sum());weights=weights[:nstates]/coverage
    q=execute(t,cmd,bandwidth,delay)
    psi,diag=propagate(u[:,:nstates],x,k,q,t[1]-t[0],p['depth']*depth_ratio,p['waist'])
    # Each retained initial state has its own target of the same index.
    out=metrics(psi,target,e,weights)
    out.update(initial_thermal_coverage=coverage,bound_state_count=len(e),**diag)
    return out

def refine_gaussian(duration,p,start,robust=False,steps=700,n=768,maxiter=25):
    t=np.linspace(0,duration,steps+1);dt=t[1]-t[0]
    x,k=grid(p['distance'],n,24)
    scen=[(1.,2.,0.)] if not robust else [(1.,2.,0.),(.9,1.6,.012*duration),(1.1,2.4,0.)]
    prepared=[]
    for ratio,bw,delay in scen:
        e,u=spectrum(x,k,p['depth']*ratio,p['waist'],count=1)
        prepared.append((ratio,bw,delay,u,translate(u,k,p['distance'])))
    def objective(c):
        cmd=command(t,duration,p['distance'],c)
        errors=[]
        for ratio,bw,delay,u,target in prepared:
            q=execute(t,cmd,bw,delay)
            psi,_=propagate(u,x,k,q,dt,p['depth']*ratio,p['waist'])
            errors.append(1-float(abs(target[:,0].conj()@psi[:,0])**2))
        return np.mean(errors)
    cs=np.linspace(0,1,401);L=p['distance'];nc=len(start)
    A=np.vstack([L*basis(cs,nc,j)/duration**j for j in range(3)])
    b=np.concatenate([trajectory(cs*duration,duration,L,derivative=j) for j in range(3)])
    lo=np.r_[np.full(401,-.199*L),np.full(401,-3.996*L/duration),np.full(401,-29.97*L/duration**2)]-b
    hi=np.r_[np.full(401,1.199*L),np.full(401,3.996*L/duration),np.full(401,29.97*L/duration**2)]-b
    trace=[]
    def callback(c):trace.append(dict(coeff=c.tolist(),objective=float(objective(c))))
    started=time.perf_counter()
    result=minimize(objective,start,method='SLSQP',constraints=[LinearConstraint(A,lo,hi)],
                    callback=callback,options=dict(maxiter=maxiter,ftol=2e-8,eps=2e-5))
    return result.x,dict(success=bool(result.success),message=str(result.message),iterations=int(result.nit),
                          objective=float(result.fun),seconds=time.perf_counter()-started,trace=trace,
                          model='Gaussian ground-state mean infidelity',training_scenarios=scen,
                          steps=steps,n=n)

def main():
    if not json.loads((ROOT/'validation/report.json').read_text())['passed']:
        raise SystemExit('Baseline validation failed')
    for name in ['raw','processed','figures']:(ROOT/'results'/name).mkdir(parents=True,exist_ok=True)
    p=parameters();out=ROOT/'results/raw'
    (out/'physical_parameters.json').write_text(json.dumps(p,indent=2))
    results=[];logs=[];waveforms={};rng=np.random.default_rng(20261028)
    holdout=np.column_stack([rng.uniform(.92,1.08,128),rng.uniform(.75,1.25,128),rng.uniform(0,.015,128)])
    np.savetxt(out/'holdout_scenarios.csv',holdout,delimiter=',',header='frequency_ratio,bandwidth_multiplier,delay_over_T',comments='')
    # Three durations only: a diagnostic, not full phase diagram or Tmin scan.
    for duration in [8.,12.,20.]:
        t=np.linspace(0,duration,2401);strategies={}
        for kind in ['minimum_jerk','sta']:
            strategies[kind]=command(t,duration,p['distance'],kind=kind)
        for robust in [False,True]:
            label='robust_harmonic' if robust else 'nominal_harmonic'
            candidates=[]
            for seed in [0,1,2]:
                c,log=optimize(duration,p['distance'],robust=robust,seed=seed)
                logs.append(dict(duration=duration,strategy=label,coeff=c.tolist(),**log))
                candidates.append((log['objective'],c))
            c=min(candidates,key=lambda z:z[0])[1]
            strategies[label]=command(t,duration,p['distance'],c)
            waveforms[f'{duration}_{label}_coeff']=c
        for label,cmd in strategies.items():
            a=audit(t,cmd,p['distance'],duration)
            q=execute(t,cmd,2.)
            ne,f=harmonic_exact(q,t[1]-t[0],destination=p['distance'])
            ftest=[]
            for w,bmult,delayfrac in holdout:
                qt=execute(t,cmd,2*bmult,duration*delayfrac)
                ftest.append(harmonic_exact(qt,t[1]-t[0],w,p['distance'])[1])
            errors=1-np.array(ftest)
            boot=np.random.default_rng(901).choice(errors,(2000,len(errors)),replace=True).mean(axis=1)
            r=dict(duration=duration,strategy=label,audit=a,harmonic_excitation=ne,harmonic_fidelity=f,
                   holdout_mean_error=float(errors.mean()),holdout_mean_error_ci95=np.quantile(boot,[.025,.975]).tolist(),
                   holdout_tail10_mean=float(np.sort(errors)[-13:].mean()),worst_sample_error=float(errors.max()))
            r['gaussian']=quantum_eval(t,cmd,p)
            results.append(r)
            waveforms[f'{duration}_{label}_cmd']=cmd
            print(f'T={duration:g} {label}: Fh={f:.6f}, Fg={r["gaussian"]["ground_fidelity"]:.6f}, feasible={a["feasible"]}',flush=True)
        waveforms[f'{duration}_t']=t
        (out/'pilot_results.json').write_text(json.dumps(results,indent=2))
        (out/'optimization_logs.json').write_text(json.dumps(logs,indent=2))
        np.savez(out/'waveforms.npz',**waveforms)
    # Quantum optimization and matched refined evaluation at one duration.
    duration=12.;t=np.linspace(0,duration,2401)
    for robust in [False,True]:
        label='robust_gaussian' if robust else 'nominal_gaussian'
        seedlabel='robust_harmonic' if robust else 'nominal_harmonic'
        start=waveforms[f'{duration}_{seedlabel}_coeff']
        c,log=refine_gaussian(duration,p,start,robust)
        logs.append(dict(duration=duration,strategy=label,coeff=c.tolist(),**log))
        cmd=command(t,duration,p['distance'],c)
        r=dict(duration=duration,strategy=label,audit=audit(t,cmd,p['distance'],duration),gaussian=quantum_eval(t,cmd,p,nstates=8))
        # Holdout Gaussian tests use new fixed scenarios; five pilot samples, not tail guarantees.
        r['gaussian_holdout']=[quantum_eval(t,cmd,p,depth_ratio=w*w,bandwidth=2*bm,delay=duration*d)
                               for w,bm,d in holdout[:5]]
        results.append(r);waveforms[f'{duration}_{label}_cmd']=cmd;waveforms[f'{duration}_{label}_coeff']=c
        print(f'{label}: Fg={r["gaussian"]["ground_fidelity"]:.8f}, success={log["success"]}',flush=True)
        (out/'pilot_results.json').write_text(json.dumps(results,indent=2))
        (out/'optimization_logs.json').write_text(json.dumps(logs,indent=2))
        np.savez(out/'waveforms.npz',**waveforms)
    # Matched thermal evaluations and fixed-control convergence, independent of optimizer grid.
    checks=[]
    for label in ['minimum_jerk','sta','nominal_harmonic','robust_harmonic','nominal_gaussian','robust_gaussian']:
        cmd=waveforms[f'12.0_{label}_cmd']
        for n,steps,margin in [(1024,2400,24),(2048,4800,24),(2048,4800,32)]:
            tt=np.linspace(0,12,steps+1);qq=np.interp(tt,t,cmd)
            m=quantum_eval(tt,qq,p,n=n,margin=margin,nstates=8)
            checks.append(dict(strategy=label,n=n,steps=steps,margin=margin,**m))
    (ROOT/'validation/pilot_convergence.json').write_text(json.dumps(checks,indent=2))
    manifest=dict(seed=20261028,python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                  scope='diagnostic pilot; no checklist gate A/B/C/D declared passed',
                  files={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest()
                         for f in ROOT.rglob('*.py')})
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
