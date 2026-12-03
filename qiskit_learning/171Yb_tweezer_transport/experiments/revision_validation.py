"""P1/P2 pointwise convergence, independent physical scans, digital realization and thermal boxes."""
from revision_core import *
from solver import thermal_weights
from numpy.polynomial.legendre import leggauss

source=json.loads((OUT/'frontier_runs.json').read_text());frozen=json.loads((ROOT/'configs/frozen_switch_controls.json').read_text())
pair=next(r for r in frozen if r['duration']==12 and r['bandwidth']==2);controls=[pair['nominal_record'],pair['robust_record']]
path=REV/'pointwise_convergence.json';table=json.loads(path.read_text()) if path.exists() else []
for T in [8.,10.,12.]:
  for bw in [.5,1.,2.,4.]:
    if any(r['T']==T and r['bw']==bw for r in table):continue
    rec=min((r for r in source if r['duration']==T and r['bandwidth']==bw and not r['robust'] and r['audit']['feasible']),key=lambda r:r['objective'])
    runs=[]
    for n,steps,margin in [(768,2400,32),(1024,2400,32),(1536,2400,32),(1536,4800,32),(1536,4800,48)]:
        err,diag=batch_errors(rec,[0],n=n,steps=steps,margin=margin);runs.append(dict(error=float(err[0]),**diag))
    for r in runs:r['absolute_change_from_finest']=abs(r['error']-runs[-1]['error'])
    table.append(dict(T=T,bw=bw,record=rec,runs=runs));write('pointwise_convergence.json',table)
    print(f'convergence T={T} b={bw}: finest={runs[-1]["error"]:.5g}',flush=True)

nn,ww=leggauss(7);ds=(.02*nn).tolist();scans=[]
for label,kwargs in [('nominal',{}),('depth_0.8',dict(depth_scale=.8)),('depth_1.2',dict(depth_scale=1.2)),
                     ('waist_0.8',dict(waist_scale=.8)),('waist_1.2',dict(waist_scale=1.2))]:
    for j,rec in enumerate(controls):
        er,diag=batch_errors(rec,ds,n=1024,steps=2400,**kwargs)
        scans.append(dict(scenario=label,strategy=['nominal','robust'][j],risk=float(np.dot(ww,er)/2),parameters=kwargs,**diag))
for bw in [.5,1,2,4]:
    for j,rec in enumerate(controls):
        r=dict(rec);r['bandwidth']=bw
        er,diag=batch_errors(r,ds,n=1024,steps=2400)
        scans.append(dict(scenario=f'bandwidth_{bw}',strategy=['nominal','robust'][j],risk=float(np.dot(ww,er)/2),parameters=dict(bandwidth=bw),**diag))
for actual in [True,False]:
    for j,rec in enumerate(controls):
        er,diag=batch_errors(rec,ds,n=1024,steps=2400,prepare_actual=actual)
        scans.append(dict(scenario='static_in_preparation_and_transport' if actual else 'transport_only_depth_quench',strategy=['nominal','robust'][j],risk=float(np.dot(ww,er)/2),
                          interpretation='Initial state is actual ground' if actual else 'Initial nominal ground, sudden depth error at t=0, final target actual ground',**diag))
write('physical_sensitivity.json',scans)

digital=[]
for period in [0.,.02,.1,.5]:
  for resolution in [0.,.001,.01]:
    for j,rec in enumerate(controls):
        er,diag=batch_errors(rec,ds,n=1024,steps=2400,sample_period=period,quantum=resolution*PAR['waist'])
        digital.append(dict(sample_period_tau=period,quantization_over_waist=resolution,strategy=['nominal','robust'][j],
                            risk=float(np.dot(ww,er)/2),**diag))
write('digital_realization.json',digital)

thermal_path=REV/'thermal_domain_convergence.json';rows=json.loads(thermal_path.read_text()) if thermal_path.exists() else []
for j,rec in enumerate(controls):
  for n,steps,margin in [(1024,2400,32),(1536,2400,48),(2048,4800,64)]:
    if any(r['strategy']==j and r['n']==n for r in rows):continue
    L,T=rec['distance'],rec['duration'];x,k=grid(L,n,margin)
    e,u=spectrum(x,k,PAR['depth'],PAR['waist'],count=210);u=u[:,e<0];e=e[e<0];target=translate(u,k,L)
    t=np.linspace(0,T,steps+1);base,B=design(t,T,L);cmd=base+B@rec['coeff'];q=execute(t,cmd,rec['bandwidth'])
    psi,diag=propagate(u,x,k,q,T/steps,PAR['depth'],PAR['waist']);M=abs(target.conj().T@psi)**2
    metrics=[]
    for temp in [.2,2.,10.]:
        w=thermal_weights(e,PAR['thermal_temperature']*temp/2)
        metrics.append(dict(temperature_uK=temp,same_state=float(w@np.diag(M)),bound_population=float(w@M.sum(axis=0)),
                             near_threshold_weight=float(w[e>-.5].sum()),min_energy=float(e.min()),max_bound_energy=float(e.max())))
    rows.append(dict(strategy=j,n=n,steps=steps,margin=margin,dx=float(x[1]-x[0]),bound_states=len(e),metrics=metrics,**diag))
    write('thermal_domain_convergence.json',rows);print(f'thermal strategy={j} n={n} margin={margin} bound={len(e)}',flush=True)
