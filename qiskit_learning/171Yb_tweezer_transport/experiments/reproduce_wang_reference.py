"""Source-parameter STA reference; no optimized coefficients inferred from plotted curves."""
from boundary_core import *
from scipy.constants import k as kb,hbar
mass=1.44316060e-25;omega=2*np.pi*90e3;U=kb*.8e-3
w=np.sqrt(4*U/(mass*omega**2));a=np.sqrt(hbar/(mass*omega));D=U/(hbar*omega);W=w/a;L=12.6e-6/a
rows=[]
for duration_us in [30.5,28.5]:
    T=duration_us*1e-6*omega
    settings=[(8192,6400),(16384,9600)]+([(32768,14400)] if duration_us==28.5 else [])
    for n,steps in settings:
        x,k=grid(L,n,4e-6/a);e,u=spectrum(x,k,D,W,count=1);target=translate(u,k,L)
        tm=(np.arange(steps)+.5)*T/steps;s=tm/T
        q=L*(MJ(s)+MJ.deriv(2)(s)/T**2)
        psi,diag=propagate(u,x,k,q,T/steps,D,W)
        r=dict(duration_us=duration_us,n=n,steps=steps,error=1-float(abs(np.vdot(target[:,0],psi[:,0]))**2),
               mass_kg=mass,omega=omega,depth_J=U,waist_m=w,distance_m=12.6e-6,**diag,
               scope='Published quintic-auxiliary STA reference only; optimized author coefficients unavailable in inspected article')
        rows.append(r);save('wang_reference_reproduction.json',rows)
        if n==32768:save('wang_reference_refined.json',r)
        print(json.dumps(r),flush=True)
