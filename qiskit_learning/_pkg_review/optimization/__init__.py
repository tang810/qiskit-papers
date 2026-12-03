"""Constrained command optimization using exact harmonic surrogate.

This is not Gaussian quantum optimal control. Gaussian refinement is a separate gate.
"""
import time
import numpy as np
from scipy.optimize import minimize, LinearConstraint
from controls import basis,trajectory
from hardware import execute

def residual_weights(t,omega):
    dt=t[1]-t[0]
    phase=omega*(len(t)-1-np.arange(len(t)-1)-.5)*dt
    return 2*np.sin(omega*dt/2)*np.exp(1j*phase)

def optimize(duration,distance,bandwidth=2.,robust=False,seed=0,ncoeff=6,steps=1200):
    t=np.linspace(0,duration,steps+1)
    base=trajectory(t,duration,distance)
    b=distance*basis(t/duration,ncoeff)
    scenarios=[(1.,bandwidth,0.)]
    if robust:
        scenarios=[(w,bandwidth*f,duration*d) for w in [.94,1.,1.06]
                   for f in [.8,1.2] for d in [0.,.012]]
    offset=[]; response=[]
    for w,bw,delay in scenarios:
        filt=execute(t,base,bw,delay)
        fb=np.array([execute(t,b[:,j],bw,delay) for j in range(ncoeff)]).T
        rw=residual_weights(t,w)
        z=rw@filt
        offset.append([np.sqrt(w/2)*(z.imag-distance),np.sqrt(w/2)*z.real])
        rb=rw@fb
        response.append(np.sqrt(w/2)*np.array([rb.imag,rb.real]))
    offset=np.array(offset); response=np.array(response)
    # Common sampled command constraints for every method. Analytic derivatives.
    cs=np.linspace(0,1,401)
    A=np.vstack([distance*basis(cs,ncoeff,j)/duration**j for j in range(3)])
    baseline=np.concatenate([trajectory(cs*duration,duration,distance,derivative=j) for j in range(3)])
    lo=np.r_[np.full(401,-.199*distance),np.full(401,-3.996*distance/duration),np.full(401,-29.97*distance/duration**2)]-baseline
    hi=np.r_[np.full(401,1.199*distance),np.full(401,3.996*distance/duration),np.full(401,29.97*distance/duration**2)]-baseline
    def fun(c):
        r=offset+np.einsum('sij,j->si',response,c)
        return np.mean(np.sum(r*r,axis=1))+1e-7*np.sum(c*c)
    def jac(c):
        r=offset+np.einsum('sij,j->si',response,c)
        return 2*np.einsum('sij,si->j',response,r)/len(offset)+2e-7*c
    rng=np.random.default_rng(seed)
    c0=np.zeros(ncoeff) if seed==0 else rng.normal(0,.002,ncoeff)
    started=time.perf_counter()
    opt=minimize(fun,c0,jac=jac,method='SLSQP',constraints=[LinearConstraint(A,lo,hi)],
                 options=dict(maxiter=400,ftol=1e-12))
    return opt.x,dict(success=bool(opt.success),message=str(opt.message),iterations=int(opt.nit),
                       objective=float(opt.fun),seconds=time.perf_counter()-started,
                       robust=robust,seed=seed,scenarios=len(scenarios),surrogate='harmonic mean excitation')
