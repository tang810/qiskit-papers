"""Distance scaling under fixed hardware and full-bound thermal evaluation."""
from boundary_core import *
from solver import thermal_weights

rows=[]
for scale in [.5,2.]:
    for T in [8.,12.,16.,24.]:
        cs=[optimize(T,LREF*scale,2.,seed=seed,maxiter=55) for seed in [0,1]]
        feasible=[r for r in cs if r['audit']['feasible']]
        if feasible:
            best=dict(min(feasible,key=lambda r:r['objective']));best['nominal_refined']=evaluate(best,n=1536,steps=4800)
            best['all_start_logs']=cs;rows.append(best)
            print(f'distance L/w={scale} T={T} error={best["nominal_refined"]["error"]:.4g}',flush=True)
        else:rows.append(dict(duration=T,distance=scale*LREF,audit=dict(feasible=False),all_start_logs=cs))
        save('distance_scan.json',rows)

source=json.loads((OUT/'strategy_switches.json').read_text())[0]
thermal=[]
for robust,label in [(False,'nominal'),(True,'robust')]:
    rec=source['robust_record' if robust else 'nominal_record'];T=rec['duration'];L=rec['distance']
    x,k=grid(L,1024,32);e,u=spectrum(x,k,PAR['depth'],PAR['waist'],count=210);u=u[:,e<0];e=e[e<0]
    target=translate(u,k,L);t=np.linspace(0,T,2401);base,B=design(t,T,L);cmd=base+B@rec['coeff'];q=execute(t,cmd,rec['bandwidth'])
    psi,diag=propagate(u,x,k,q,T/2400,PAR['depth'],PAR['waist']);M=abs(target.conj().T@psi)**2
    for temperature_uK in [.2,2.,10.]:
        energytemp=PAR['thermal_temperature']*temperature_uK/2
        wt=thermal_weights(e,energytemp)
        for cutoff in [16,32,len(e)]:
            coverage=float(wt[:cutoff].sum());w=wt[:cutoff]/coverage
            thermal.append(dict(strategy=label,temperature_uK=temperature_uK,cutoff=cutoff,coverage=coverage,
                                 same_state_fidelity=float(w@np.diag(M)[:cutoff]),
                                 bound_survival=float(w@M[:,:cutoff].sum(axis=0)),bound_count=len(e)))
    save('full_bound_thermal.json',thermal)
