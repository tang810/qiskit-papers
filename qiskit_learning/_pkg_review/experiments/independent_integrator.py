"""Independent adaptive Runge-Kutta time integration of spectral TDSE."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'experiments'))
import numpy as np
from scipy.integrate import solve_ivp
from scipy.fft import fft,ifft
from pilot import parameters
from solver import grid,spectrum,translate,propagate,potential
from controls import trajectory
from hardware import execute

p=parameters();x,k=grid(6.,512,18);T=12.;D=20.;W=np.sqrt(4*D)
e,u=spectrum(x,k,D,W,count=1);target=translate(u,k,6.)[:,0]
def q(t):return float(trajectory(t,T,6.,'minimum_jerk'))
def rhs(t,psi):return -1j*(ifft(.5*k*k*fft(psi))+potential(x,q(t),D,W)*psi)
ref=solve_ivp(rhs,[0,T],u[:,0],method='DOP853',atol=1e-11,rtol=1e-10)
fref=float(abs(target.conj()@ref.y[:,-1])**2)
t=np.linspace(0,T,2401);path=execute(t,trajectory(t,T,6.))
psi,diag=propagate(u,x,k,path,T/2400,D,W)
f=float(abs(target.conj()@psi[:,0])**2)
report=dict(reference='adaptive DOP853 spectral TDSE; continuous ideal MJ',success=bool(ref.success),
            reference_fidelity=fref,split_step_fidelity=f,absolute_difference=abs(f-fref),rhs_evaluations=ref.nfev,
            passed=bool(ref.success and abs(f-fref)<2e-6),note='One Gaussian ideal waveform only; not all optimized noisy cases')
(ROOT/'validation/independent_integrator.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if not report['passed']:raise SystemExit(1)
