"""Major-revision calculations. Explicit batched Gaussian propagation and budget units."""
from boundary_core import *
from functools import lru_cache
from scipy.fft import fft,ifft

REV=ROOT/'results/major_revision';REV.mkdir(exist_ok=True)
def write(name,data):
    (REV/name).write_text(json.dumps(data,indent=2),encoding='utf-8')

@lru_cache(maxsize=1024)
def ground_cached(L,n,margin,depth,waist,center=0.):
    x,k=grid(L,n,margin)
    e,u=spectrum(x,k,depth,waist,center=center,count=1)
    return x,k,u[:,0]

def batch_errors(rec,deltas,n=768,steps=1200,margin=32,waist_scale=1.,depth_scale=1.,
                 prepare_actual=True,sample_period=0.,quantum=0.,bandwidth_multipliers=None,delays=None):
    T,L,bw=rec['duration'],rec['distance'],rec['bandwidth'];nc=len(rec['coeff'])
    t=np.linspace(0,T,steps+1);base,B=design(t,T,L,rec['family'],nc,bw);cmd=base+B@rec['coeff']
    q=execute(t,cmd,bw,sample_period=sample_period,quantum=quantum)
    if bandwidth_multipliers is not None:
        q=np.array([execute(t,cmd,bw*float(mult),float(delay),sample_period,quantum)
                    for mult,delay in zip(bandwidth_multipliers,delays)]).T
    W=PAR['waist']*waist_scale;D=PAR['depth']*depth_scale*(1+np.asarray(deltas))
    us=[];targets=[]
    for depth in D:
        x,k,u=ground_cached(float(L),n,float(margin),float(depth if prepare_actual else PAR['depth']*depth_scale),float(W))
        _,_,target0=ground_cached(float(L),n,float(margin),float(depth),float(W))
        us.append(u);targets.append(ifft(fft(target0)*np.exp(-1j*k*L)))
    psi=np.array(us).T;target=np.array(targets).T;dt=T/steps;kin=np.exp(-.5j*k*k*dt)[:,None]
    for center in q:
        ex=np.exp(-2*((x-center)/W)**2)[:,None] if np.ndim(center)==0 else np.exp(-2*((x[:,None]-center[None,:])/W)**2)
        phase=np.exp(.5j*dt*ex*D[None,:])
        psi=phase*ifft(kin*fft(phase*psi,axis=0),axis=0)
    F=abs(np.sum(target.conj()*psi,axis=0))**2
    return 1-F,dict(n=n,steps=steps,margin=margin,dt=dt,norm_error=float(np.max(abs(np.sum(abs(psi)**2,axis=0)-1))),
                    final_edge_population=float(np.max(np.sum(abs(psi[(x<x[0]+3)|(x>x[-1]-3)])**2,axis=0))))

def tail_statistics(errors):
    a=np.asarray(errors);descending=np.sort(a)[::-1];mass=.05*len(a);whole=int(np.floor(mass));fraction=mass-whole
    tail=(descending[:whole].sum()+(fraction*descending[whole] if fraction else 0.))/mass
    return dict(mean=float(a.mean()),q95=float(np.quantile(a,.95)),worst_sample=float(a.max()),
                empirical_cvar95=float(tail),count=len(a))

def record_from_coeff(T,L,bw,family,coeff):
    return dict(duration=T,distance=L,bandwidth=bw,family=family,coeff=np.asarray(coeff).tolist())
