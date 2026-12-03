"""Mandatory simple comparator: analytic inverse of the assumed one-pole actuator."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'experiments'))
import numpy as np
from numpy.polynomial import Polynomial as P
from controls import trajectory
from solver import grid,spectrum,translate,propagate,harmonic_exact
from hardware import execute,audit
from pilot import parameters

p=parameters();poly=P([0]*6+[462,-1980,3465,-3080,1386,-252]);L=p['distance']
x,k=grid(L,1024,24);e,u=spectrum(x,k,p['depth'],p['waist'],count=1);target=translate(u,k,L)[:,0]
results=[]
for T in [8.,12.,20.]:
    t=np.linspace(0,T,2401);s=t/T
    # q_STA and its derivative from qc; degree 11 gives stationary smooth command endpoints.
    trap_poly=poly+poly.deriv(2)/T**2
    for bw in [.5,1.,2.,4.,8.]:
        cmd=L*(trap_poly(s)+trap_poly.deriv()(s)/(T*bw))
        path=execute(t,cmd,bw)
        a=audit(t,cmd,L,T)
        ne,fh=harmonic_exact(path,t[1]-t[0],destination=L)
        psi,diag=propagate(u,x,k,path,t[1]-t[0],p['depth'],p['waist'])
        fg=float(abs(target.conj()@psi[:,0])**2)
        results.append(dict(duration=T,bandwidth=bw,audit=a,harmonic_fidelity=fh,gaussian_fidelity=fg,
                            max_actual_minus_ideal=float(np.max(abs(path-L*trap_poly((t[:-1]+(t[1]-t[0])/2)/T))))))
print(json.dumps(results,indent=2))
(ROOT/'results/raw/inverse_compensation.json').write_text(json.dumps(results,indent=2))
