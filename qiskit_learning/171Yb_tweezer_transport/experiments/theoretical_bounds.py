"""Independent necessary bounds and inverse-compensation feasibility corridor.

Reachability bound applies ONLY to the harmonic model. Kinematic command bound
also applies to Gaussian experiments sharing the specified command endpoints.
"""
from boundary_core import *
from scipy.optimize import brentq

def command_time_lower(L):
    return 2*np.sqrt(L/AMAX) if L<=VMAX*VMAX/AMAX else L/VMAX+VMAX/AMAX

def support_bound(T,L,b,N=32768,angles=360):
    # Input-amplitude relaxation; velocity/acceleration/endpoints dropped, enlarging reachability.
    h=T/N;r=(np.arange(N)+.5)*h;A=b/(b*b+1)
    K=np.array([A*(np.exp(-b*r)-np.cos(r)+b*np.sin(r)),A*(-b*np.exp(-b*r)+np.sin(r)+b*np.cos(r))])
    qlo=-.2*LREF;qhi=2.2*LREF
    # A priori composite-midpoint integration bound for Lipschitz support integrand.
    lip=np.hypot(A*(2*b+1),A*(b*b+b+1))
    # Tighter pointwise command envelopes follow from fixed endpoint positions,
    # zero endpoint velocities, speed and acceleration limits.
    time=T-r
    lower=np.maximum.reduce([np.full(N,qlo),-VMAX*time,-.5*AMAX*time*time,
                             L-VMAX*(T-time),L-.5*AMAX*(T-time)**2])
    upper=np.minimum.reduce([np.full(N,qhi),VMAX*time,.5*AMAX*time*time,
                             L+VMAX*(T-time),L+.5*AMAX*(T-time)**2])
    ksup=np.hypot(A*(2+b),A*(2*b+1))
    enclosure=(max(abs(qlo),abs(qhi))*lip+max(VMAX,AMAX*T)*ksup)*T*T/(4*N)
    if np.any(lower>upper+1e-10):
        return dict(T=T,L=L,bandwidth=b,command_infeasible=True,harmonic_infidelity_lower=None)
    gap=0.;best_angle=0.
    for angle in np.linspace(0,2*np.pi,angles,endpoint=False):
        direction=np.array([np.cos(angle),np.sin(angle)]);projection=direction@K
        support=h*np.maximum(lower*projection,upper*projection).sum()+enclosure
        this=direction[0]*L-support
        if this>gap:gap=this;best_angle=angle
    return dict(T=T,L=L,bandwidth=b,residual_distance_lower=max(0.,gap),
                harmonic_infidelity_lower=float(1-np.exp(-max(0.,gap)**2/2)),
                quadrature_support_upper_error=enclosure,N=N,angles=angles,direction=best_angle,
                scope='Global harmonic pointwise-envelope relaxation; never transferred to Gaussian fidelity')

def gaussian_probability_time_bound(L,epsilon):
    # Exact bounded-force Hilbert-norm inequality; stationary moments are evaluated numerically.
    x,k,u,target=stationary(L,n=2048,margin=48)
    xrms=float(np.linalg.norm(x*u));prms=float(np.linalg.norm(ifft(k*fft(u))))
    amax=2*PAR['depth']*np.exp(-.5)/PAR['waist']
    best=0.;bestR=0.;bestprob=0.
    for R in np.linspace(.25,min(L-.01,8),400):
        pt=float(np.sum(abs(target[abs(x-L)<=R])**2))
        required=(L-R)*np.sqrt(max(0.,pt-np.sqrt(epsilon)))
        gap=required-xrms
        if gap<=0:continue
        bound=(-prms+np.sqrt(prms*prms+2*amax*gap))/amax
        if bound>best:best=bound;bestR=R;bestprob=pt
    return dict(distance=L,epsilon=epsilon,gaussian_probability_time_lower=best,
                radius=bestR,target_window_probability=bestprob,xrms_initial=xrms,prms_initial=prms,force_max=amax,
                statement='F0>=1-epsilon implies target-window population >=p_target-sqrt(epsilon); bounded-force position norm yields necessary T')

def inverse_audit(T,L,b):
    # All polynomial extrema on [0,1]; the mathematical criterion is exact,
    # roots are evaluated in floating point with a conservative reporting tolerance.
    q,_=polys(T,L,'inverse',bw=b);constraints=[]
    limits=[(-.2*LREF,2.2*LREF),(-VMAX,VMAX),(-AMAX,AMAX)]
    feasible=True
    for j,(lo,hi) in enumerate(limits):
        poly=q.deriv(j)/T**j;roots=poly.deriv().roots()
        ss=[0.,1.]+[float(z.real) for z in roots if abs(z.imag)<1e-7 and 0<z.real<1]
        values=poly(np.array(ss));mn=float(values.min());mx=float(values.max())
        feasible=feasible and mn>=lo-1e-6 and mx<=hi+1e-6
        constraints.append(dict(order=j,minimum=mn,maximum=mx,lower=lo,upper=hi))
    return feasible,constraints

if __name__=='__main__':
    rows=[support_bound(T,LREF,b) for b in [.5,1.,2.,4.] for T in [2.,3.,4.,5.,6.,8.]]
    save('necessary_bounds.json',dict(command_minimum_time=command_time_lower(LREF),support=rows,
                                     gaussian_probability_bounds=[gaussian_probability_time_bound(LREF,e) for e in [.1,.01,.001,.0001]]))
    corridors=[]
    for T in [5.,6.,8.,10.,12.,16.]:
        gridb=np.geomspace(.05,64,160)
        feas=[inverse_audit(T,LREF,b)[0] for b in gridb]
        transitions=[]
        for j in range(len(gridb)-1):
            if feas[j]!=feas[j+1]:
                low,high=gridb[j:j+2]
                for _ in range(45):
                    middle=(low+high)/2
                    if inverse_audit(T,LREF,middle)[0]==feas[j]:low=middle
                    else:high=middle
                transitions.append((low+high)/2)
        corridors.append(dict(duration=T,bandwidth_transitions=transitions,feasible_bandwidth_grid=[float(b) for b,f in zip(gridb,feas) if f]))
    save('inverse_feasibility_corridor.json',corridors)
    print(json.dumps(dict(command_minimum_time=command_time_lower(LREF),inverse_transitions=[(r['duration'],r['bandwidth_transitions']) for r in corridors]),indent=2))
