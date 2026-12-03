"""Run before performance sweeps. Writes every attempted check and fails closed."""
import sys,json,platform,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np
import scipy
from controls import trajectory
from hardware import execute
from solver import grid,spectrum,propagate,harmonic_exact,translate

def run():
    folder=ROOT/'validation';folder.mkdir(exist_ok=True)
    rows=[]
    # Shallow reference supports moderate grid size; deeper physical scenario separately tested.
    depth=20.;waist=np.sqrt(4*depth);distance=6.;duration=12.
    for model in ['harmonic','gaussian']:
        for n,steps,margin in [(512,600,16),(1024,1200,16),(1024,2400,16),(2048,2400,16),(2048,2400,24)]:
            x,k=grid(distance,n,margin)
            e,u=spectrum(x,k,depth,waist,count=1,model=model)
            target=translate(u,k,distance)
            for kind in ['minimum_jerk','sta']:
                t=np.linspace(0,duration,steps+1)
                q=execute(t,trajectory(t,duration,distance,kind))
                psi,diag=propagate(u,x,k,q,t[1]-t[0],depth,waist,model)
                f=float(abs(target[:,0].conj()@psi[:,0])**2)
                _,exact=harmonic_exact(q,t[1]-t[0],destination=distance)
                rows.append(dict(model=model,n=n,steps=steps,margin=margin,kind=kind,
                                 fidelity=f,harmonic_exact=exact,**diag))
    # Spectral eigenstates vs independent finite-difference stationary method.
    from scipy.linalg import eigh_tridiagonal
    x,k=grid(distance,2048,16);dx=x[1]-x[0]
    e,u=spectrum(x,k,depth,waist,count=5)
    v=-depth*np.exp(-2*x*x/waist**2)
    ef=eigh_tridiagonal(1/dx**2+v,np.full(len(x)-1,-.5/dx**2),select='i',select_range=(0,4))[0]
    harmonic_error=max(abs(r['fidelity']-r['harmonic_exact']) for r in rows if r['model']=='harmonic' and r['steps']==2400)
    norm_error=max(abs(z-1) for r in rows for z in r['norm'])
    convergence={}
    for kind in ['minimum_jerk','sta']:
        sub=[r for r in rows if r['model']=='gaussian' and r['kind']==kind]
        convergence[kind]=dict(time_error=abs(sub[2]['fidelity']-sub[1]['fidelity']),
                               space_error=abs(sub[3]['fidelity']-sub[2]['fidelity']),
                               domain_error=abs(sub[4]['fidelity']-sub[3]['fidelity']))
    ok=(harmonic_error<2e-5 and norm_error<1e-10 and
        max(v for c in convergence.values() for v in c.values())<2e-4 and max(abs(e-ef))<2e-3)
    report=dict(passed=bool(ok),harmonic_absolute_fidelity_error=harmonic_error,
                norm_error=norm_error,convergence=convergence,stationary_fd_error=float(max(abs(e-ef))),
                coverage='Ground-state ideal trajectories only; not full checklist gate A',
                rows=rows,versions=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__))
    (folder/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))
    if not ok:raise SystemExit('Validation failed; performance sweeps prohibited')
if __name__=='__main__':run()
