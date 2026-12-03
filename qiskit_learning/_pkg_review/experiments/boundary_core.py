"""Version-2 frozen command-space benchmark, exact discrete adjoint.

All comparison adapters are explicitly distinguished from author-code reproductions.
"""
import sys,json,time,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'experiments'))
import numpy as np
from numpy.polynomial import Polynomial as P
from scipy.fft import fft,ifft
from scipy.optimize import minimize,LinearConstraint
from controls import MJ,SMOOTH9,basis
from hardware import execute
from solver import grid,spectrum,translate,propagate,harmonic_exact
from pilot import parameters

PAR=parameters();LREF=PAR['distance'];VMAX=4*LREF/12;AMAX=30*LREF/144
SMOOTH11=P([0]*6+[462,-1980,3465,-3080,1386,-252])
OUT=ROOT/'results/boundary_study';OUT.mkdir(exist_ok=True)

def polys(T,L,family='poly',ncoeff=6,bw=2):
    if family=='sta':return L*(SMOOTH9+SMOOTH9.deriv(2)/T**2),[]
    if family=='inverse':
        q=L*(SMOOTH11+SMOOTH11.deriv(2)/T**2)
        return q+q.deriv()/(bw*T),[]
    env=P([0,0,0,64,-192,192,-64]);z=P([-1,2])
    return L*MJ,[L*env*z**j for j in range(ncoeff)]

def design(t,T,L,family='poly',ncoeff=6,bw=2):
    s=t/T
    base,ps=polys(T,L,family,ncoeff,bw)
    if family in ['sta','inverse','mj']:return base(s),np.empty((len(t),0))
    if family=='poly':return base(s),np.array([b(s) for b in ps]).T
    if family=='sinc':
        # One deterministic randomized sinc block; this is not full dCRAB.
        rng=np.random.default_rng(4001)
        frequencies=rng.uniform(1,6,ncoeff);centers=rng.uniform(.1,.9,ncoeff)
        B=np.array([64*s**3*(1-s)**3*np.sinc(f*(s-c)) for f,c in zip(frequencies,centers)]).T
        return base(s),L*B
    if family=='wang17':
        # Source Eqs 5-8 basis; smooth common endpoint base differs from published quintic.
        B=[];eps=1e-4;ss=np.linspace(0,1,20001)
        envelope=P([0,0,0,-1,3,-3,1])
        for k in range(1,11):
            norm=np.max(abs(envelope(ss)*np.sin(k*np.pi*ss)))
            value=envelope(s)*np.sin(k*np.pi*s)/norm
            d2=(envelope.deriv(2)(s)*np.sin(k*np.pi*s)+2*envelope.deriv()(s)*k*np.pi*np.cos(k*np.pi*s)
                -envelope(s)*(k*np.pi)**2*np.sin(k*np.pi*s))/norm
            B.append(L*(value+d2/T**2))
        for k in range(4,11):
            norm=np.max(abs(envelope(ss)*np.sin(k*np.pi*ss)))
            B.append(L*envelope(s)*np.sin(k*np.pi*s)/norm)
        return L*(SMOOTH9(s)+SMOOTH9.deriv(2)(s)/T**2),np.array(B).T
    raise ValueError(family)

def smooth_audit(t,cmd,T,L):
    dt=t[1]-t[0];v=np.gradient(cmd,dt,edge_order=2);a=np.gradient(v,dt,edge_order=2)
    return dict(feasible=bool(cmd.min()>=-.2*LREF-2e-6 and cmd.max()<=2.2*LREF+2e-6
                              and abs(v).max()<=VMAX+2e-5 and abs(a).max()<=AMAX+2e-5),
                vmax=float(abs(v).max()),amax=float(abs(a).max()),qmin=float(cmd.min()),qmax=float(cmd.max()))

def stationary(L,n=768,margin=24,ratio=1):
    x,k=grid(L,n,margin);D=PAR['depth']*ratio
    e,u=spectrum(x,k,D,PAR['waist'],count=1)
    return x,k,u[:,0],translate(u,k,L)[:,0]

def fourier_polynomial(T,L,bw,frequencies=(.94,1.06)):
    N=len(frequencies);s=P([0,1]);g=s**(2*N+2)*P([1,-1])**(2*N+2)*P([1,-2])
    acceleration=g
    for w in frequencies:acceleration=acceleration.deriv(2)/T**2+w*w*acceleration
    q=T*T*acceleration.integ(2);q=q*(L/q(1))
    return q+q.deriv()/(bw*T)

def adjoint(q,dt,x,k,u,target,depth):
    # Two stored states per step allow the exact Strang discrete gradient.
    N=len(q);first=np.empty((N,len(x)),complex);last=np.empty_like(first)
    kinetic=np.exp(-.5j*k*k*dt);psi=u.copy();W=PAR['waist']
    for j,center in enumerate(q):
        phase=np.exp(.5j*dt*depth*np.exp(-2*((x-center)/W)**2))
        a=phase*psi;psi=phase*ifft(kinetic*fft(a));first[j]=a;last[j]=psi
    amp=np.vdot(target,psi);lam=amp*target;grad=np.empty(N)
    for j in range(N-1,-1,-1):
        d=x-q[j];ex=np.exp(-2*(d/W)**2);phase=np.exp(.5j*dt*depth*ex)
        vp=-4*depth*d*ex/W**2
        la=ifft(kinetic.conj()*fft(phase.conj()*lam))
        grad[j]=-2*np.real(np.vdot(lam,-.5j*dt*vp*last[j])+np.vdot(la,-.5j*dt*vp*first[j]))
        lam=phase.conj()*la
    return float(1-abs(amp)**2),grad

def scenarios(bw,robust):
    # Fixed absolute delay, unlike the pilot's duration-dependent delay fractions.
    return [(1.,bw,0.)] if not robust else [(1.,bw,0.),(.9,.8*bw,.12),(1.1,1.2*bw,0.)]

def optimize(T,L,bw=2.,family='poly',robust=False,seed=0,maxiter=55,steps=900,n=768,start_mode=None,
             propagation_budget=None,record_trace=False,start_coeff=None,training_scenarios_override=None,training_weights=None):
    nc=17 if family=='wang17' else 6
    t=np.linspace(0,T,steps+1);base,B=design(t,T,L,family,nc,bw);dt=T/steps
    # Family-independent physical constraints; sample grid is identical.
    tc=np.linspace(0,T,1601);bc,BC=design(tc,T,L,family,nc,bw);dc=tc[1]-tc[0]
    if family=='poly':
        bp,bps=polys(T,L,family,nc,bw)
        cb=np.concatenate([bp.deriv(j)(tc/T)/T**j for j in range(3)])
        CA=np.vstack([np.array([bp_.deriv(j)(tc/T)/T**j for bp_ in bps]).T for j in range(3)])
    else:
        cb=np.r_[bc,np.gradient(bc,dc,edge_order=2),np.gradient(np.gradient(bc,dc,edge_order=2),dc,edge_order=2)]
        V=np.gradient(BC,dc,axis=0,edge_order=2);A=np.gradient(V,dc,axis=0,edge_order=2);CA=np.vstack([BC,V,A])
    m=len(tc);lo=np.r_[np.full(m,-.2*LREF),np.full(m,-.998*VMAX),np.full(m,-.998*AMAX)]-cb
    hi=np.r_[np.full(m,2.2*LREF),np.full(m,.998*VMAX),np.full(m,.998*AMAX)]-cb
    constraints=[LinearConstraint(CA,lo,hi)]
    equality=None
    if family=='wang17':
        # Physical endpoint speed/acceleration are extra constraints absent in source construction.
        # A numerical endpoint derivative grid is inadequate here; impose common sampled endpoint v/a.
        # Base is smooth; basis blocks must cancel endpoint derivatives.
        tt=np.linspace(0,T,20001);bb,BD=design(tt,T,L,family,nc,bw);dd=tt[1]-tt[0]
        vv=np.gradient(BD,dd,axis=0,edge_order=2);aa=np.gradient(vv,dd,axis=0,edge_order=2)
        endpoint=np.vstack([vv[0],vv[-1],aa[0],aa[-1]])
        # Endpoint cancellation constraints can be rank-deficient; SVD supplies independent rows.
        _,sv,Vh=np.linalg.svd(endpoint,full_matrices=False);rank=np.sum(sv>1e-6)
        equality=Vh[:rank]
        constraints.append(LinearConstraint(Vh[:rank],np.zeros(rank),np.zeros(rank)))
    prepared=[]
    training=training_scenarios_override if training_scenarios_override is not None else scenarios(bw,robust)
    for ratio,band,delay in training:
        x,k,u,target=stationary(L,n=n,ratio=ratio)
        qb=execute(t,base,band,delay);QB=np.array([execute(t,B[:,j],band,delay) for j in range(nc)]).T
        prepared.append((ratio,x,k,u,target,qb,QB))
    calls=0;started=time.perf_counter();cache={};trace=[];best_value=np.inf;best_coeff=None
    class BudgetExhausted(Exception):pass
    def feasible_coeff(c):
        value=CA@c
        return bool(np.all(value>=lo-1e-6) and np.all(value<=hi+1e-6)
                    and (equality is None or np.max(abs(equality@c))<1e-6))
    def fun(c):
        nonlocal calls,best_value,best_coeff
        key=c.tobytes()
        if key not in cache:
            if propagation_budget is not None and 2*len(prepared)*(calls+1)>propagation_budget:raise BudgetExhausted()
            loss=0.;g=np.zeros(nc)
            for j,(ratio,x,k,u,target,qb,QB) in enumerate(prepared):
                value,qg=adjoint(qb+QB@c,dt,x,k,u,target,PAR['depth']*ratio)
                weight=1. if training_weights is None else float(training_weights[j])
                loss+=weight*value;g+=weight*(QB.T@qg)
            divisor=len(prepared) if training_weights is None else sum(training_weights)
            cache.clear();cache[key]=(loss/divisor,g/divisor);calls+=1
            if record_trace or propagation_budget is not None:
                feasible=feasible_coeff(c)
                if feasible and loss/divisor<best_value:best_value=loss/divisor;best_coeff=c.copy()
                trace.append(dict(call=calls,sweeps=2*len(prepared)*calls,loss=loss/divisor,feasible=feasible,coeff=c.tolist(),best_loss=best_value if np.isfinite(best_value) else None))
        return cache[key]
    # Common-setting adapters use a common coefficient safeguard; the published
    # Wang coefficient box is NOT imposed here, to avoid handicapping that basis.
    bounds=[(-.5,.5)]*nc
    c0=np.zeros(nc)
    mode=start_mode or ('zero' if seed==0 else 'harmonic')
    if mode=='small_random':c0=np.random.default_rng(seed).normal(0,1e-4,nc)
    if mode=='random_feasible':
        c0=np.random.default_rng(seed+20261102).normal(0,.015,nc)
        if equality is not None:c0=c0-equality.T@(equality@c0)
        for _ in range(40):
            if feasible_coeff(c0):break
            c0*=.5
    if mode=='harmonic':
        # Avoid the vanishing Gaussian gradient of a waveform that completely misses its target.
        offsets=[];responses=[]
        for ratio,x,k,u,target,qb,QB in prepared:
            om=np.sqrt(ratio);phase=om*(len(qb)-np.arange(len(qb))-.5)*dt
            kernel=2*np.sin(om*dt/2)*np.exp(1j*phase)
            z=kernel@qb;Z=kernel@QB
            offsets.append(np.sqrt(om/2)*np.array([z.imag-L,z.real]))
            responses.append(np.sqrt(om/2)*np.array([Z.imag,Z.real]))
        off=np.array(offsets);resp=np.array(responses)
        def hf(c):
            residual=off+np.einsum('sij,j->si',resp,c)
            return np.mean(np.sum(residual**2,axis=1)),2*np.einsum('sij,si->j',resp,residual)/len(off)
        hs=minimize(hf,c0,jac=True,method='SLSQP',constraints=constraints,bounds=bounds,
                    options=dict(maxiter=150,ftol=1e-12))
        c0=hs.x
    if start_coeff is not None:c0=np.asarray(start_coeff).copy()
    try:
        result=minimize(fun,c0,jac=True,method='SLSQP',constraints=constraints,bounds=bounds,
                        options=dict(maxiter=maxiter,ftol=1e-10))
    except BudgetExhausted:
        from scipy.optimize import OptimizeResult
        result=OptimizeResult(x=best_coeff if best_coeff is not None else c0,fun=best_value,
                              success=False,message='Propagation sweep budget exhausted',nit=calls)
    if propagation_budget is not None and best_coeff is not None:
        result.x=best_coeff;result.fun=best_value
    td=np.linspace(0,T,16001);bd,BD=design(td,T,L,family,nc,bw)
    record=dict(duration=T,distance=L,bandwidth=bw,family=family,robust=robust,seed=seed,
                success=bool(result.success),message=str(result.message),objective=float(result.fun),
                iterations=int(result.nit),objective_calls=calls,scenario_propagations=calls*len(prepared),
                seconds=time.perf_counter()-started,coeff=result.x.tolist(),audit=smooth_audit(td,bd+BD@result.x,T,L),
                start_mode=mode,
                grid=dict(n=n,steps=steps),constraints=dict(vmax=VMAX,amax=AMAX,qmin=-.2*LREF,qmax=2.2*LREF))
    if record_trace or propagation_budget is not None:record.update(trace=trace,propagation_sweeps=2*calls*len(prepared),propagation_budget=propagation_budget,
                                                                  training_scenarios=training,training_weights=training_weights,
                                                                  budget_note='One forward or one adjoint dynamics sweep is one unit; classical/eigensolver setup excluded',initial_coeff=c0.tolist())
    return record

def evaluate(record,n=1024,steps=2400,ratio=1.,bandmult=1.,delay=0.):
    T,L,bw=record['duration'],record['distance'],record['bandwidth'];family=record['family']
    t=np.linspace(0,T,steps+1);base,B=design(t,T,L,family,17 if family=='wang17' else 6,bw)
    cmd=base+(B@record['coeff'] if len(record.get('coeff',[])) else 0)
    x,k,u,target=stationary(L,n=n,margin=32,ratio=ratio)
    q=execute(t,cmd,bw*bandmult,delay)
    psi,diag=propagate(u,x,k,q,T/steps,PAR['depth']*ratio,PAR['waist'])
    f=float(abs(np.vdot(target,psi[:,0]))**2)
    return dict(fidelity=f,error=1-f,norm=diag['norm'][0],edge=diag['max_edge_population'])

def save(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2),encoding='utf-8')
