"""Common-physics source-equation adapters; not equivalent to reproducing authors' optimizers."""
from boundary_core import *

def fourier_polynomial(T,L,bw,frequencies=(.94,1.06)):
    # Guery-Odelin/Muga differential-operator construction, with a higher endpoint
    # order chosen to satisfy the benchmark's common acceleration boundary conditions.
    N=len(frequencies);s=P([0,1]);g=s**(2*N+2)*(P([1,-1]))**(2*N+2)*P([1,-2])
    acceleration=g
    for w in frequencies:acceleration=acceleration.deriv(2)/T**2+w*w*acceleration
    q=T*T*acceleration.integ(2);q=q*(L/q(1))
    return q+q.deriv()/(bw*T)

path=OUT/'fair_comparison.json';rows=json.loads(path.read_text()) if path.exists() else []
rs=json.loads((OUT/'frontier_runs.json').read_text())
for T,bw in [(8.,2.),(12.,2.),(12.,1.),(16.,2.)]:
    for family in ['poly','sinc','wang17']:
        for robust in [False,True]:
            if any(r['duration']==T and r['bandwidth']==bw and r['family']==family and r['robust']==robust for r in rows):continue
            candidates=[]
            if family=='poly':candidates=[r for r in rs if r['duration']==T and r['bandwidth']==bw and r['robust']==robust and r['audit']['feasible']]
            else:
                for seed in [0,1]:candidates.append(optimize(T,LREF,bw,family,robust,seed=seed,maxiter=45))
            best=min(candidates,key=lambda x:x['objective'])
            best=dict(best);best['all_start_logs']=candidates
            best['nominal_refined']=evaluate(best)
            # Frozen test distribution; same exact scenarios and numerical grid for all families.
            rng=np.random.default_rng(29001)
            samples=np.column_stack([rng.uniform(.9,1.1,32),rng.uniform(.8,1.2,32),rng.uniform(0,.12,32)])
            er=[evaluate(best,ratio=d,bandmult=b,delay=delay)['error'] for d,b,delay in samples]
            best['test_errors']=er;best['test_mean_error']=float(np.mean(er))
            best['test_scenarios']=samples.tolist();best['adapter_scope']='Common Yb fixed-depth benchmark; optimizer and boundary adaptations explicitly documented'
            rows.append(best);save('fair_comparison.json',rows)
            print(f'fair T={T} b={bw} family={family} robust={robust} test={np.mean(er):.4g} feasible={best["audit"]["feasible"]}',flush=True)

# Analytic baselines share all physics and evaluation scenarios; infeasible controls excluded.
anal=[]
for T,bw in [(8.,2.),(12.,2.),(12.,1.),(16.,2.)]:
    for family in ['mj','sta','inverse','fourier2014']:
        tt=np.linspace(0,T,16001)
        if family=='fourier2014':qpoly=fourier_polynomial(T,LREF,bw);cmd=qpoly(tt/T)
        else:qpoly,_=polys(T,LREF,family,bw=bw);cmd=qpoly(tt/T)
        a=smooth_audit(tt,cmd,T,LREF);t=np.linspace(0,T,2401);qcmd=qpoly(t/T);q=execute(t,qcmd,bw)
        x,k,u,target=stationary(LREF,n=1024);psi,diag=propagate(u,x,k,q,T/2400,PAR['depth'],PAR['waist'])
        F=float(abs(np.vdot(target,psi[:,0]))**2)
        vals=[]
        for om in [.94,1.06]:vals.append(harmonic_exact(q,T/2400,om,LREF)[0])
        anal.append(dict(duration=T,bandwidth=bw,family=family,audit=a,gaussian_error=1-F,harmonic_excitation_at_design_frequencies=vals))
save('analytic_comparators.json',anal)
