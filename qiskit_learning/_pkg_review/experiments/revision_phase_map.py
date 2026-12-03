"""P0: physical-parameter policy library and fixed-policy risk regions, plus retuning distinction."""
from revision_core import *
from numpy.polynomial.legendre import leggauss
from scipy.optimize import brentq

SIGMAS=[0.,.005,.01,.02,.04,.08,.12]
nodes,weights=leggauss(7);weights=weights/2
delta_values=sorted(set([0.,-.002,.002,-.004,.004,-.008,.008,-.016,.016]+[round(float(s*z),12) for s in SIGMAS for z in nodes]))
base=json.loads((OUT/'frontier_runs.json').read_text());frozen=json.loads((ROOT/'configs/frozen_switch_controls.json').read_text())
policies_path=REV/'phase_policies.json';policies=json.loads(policies_path.read_text()) if policies_path.exists() else []
results_path=REV/'phase_risks.json';results=json.loads(results_path.read_text()) if results_path.exists() else []
write('protocol.json',dict(date='2026-11-02',times=[8,12,16],bandwidths=[.5,1,2,4],distances_over_waist=[.5,1,2],
    depth_halfwidths=SIGMAS,training='Nominal or original combined-error three-scenario objective; held fixed during depth-only evaluation',
    depth_error_preparation='Same static multiplicative error in initial eigenstate, dynamics and final eigenstate',
    classification_tolerance='max(5e-7,0.005*min(mean risk)); untested/failed controls never imply impossibility',
    policy_scope='Library of locally optimized fixed policies; not a global boundary between method classes'))
for scale in [.5,1.,2.]:
  for T in [8.,12.,16.]:
    for bw in [.5,1.,2.,4.]:
      if any(r['scale']==scale and r['T']==T and r['bw']==bw for r in results):continue
      pair=[];meta=[]
      for robust in [False,True]:
        old=next((r for r in policies if r['scale']==scale and r['T']==T and r['bw']==bw and r['robust']==robust),None)
        if old is None:
            existing=[r for r in base if scale==1 and r['duration']==T and r['bandwidth']==bw and r['robust']==robust and r['audit']['feasible']]
            exact=next((r for r in frozen if scale==1 and r['duration']==T and r['bandwidth']==bw),None)
            if exact:rec=exact['robust_record' if robust else 'nominal_record'];candidates=[rec]
            elif existing:rec=min(existing,key=lambda r:r['objective']);candidates=existing
            else:
                candidates=[optimize(T,LREF*scale,bw,robust=robust,seed=s,maxiter=45) for s in [0,1]]
                feasible=[r for r in candidates if r['audit']['feasible']]
                rec=min(feasible,key=lambda r:r['objective']) if feasible else None
            old=dict(scale=scale,T=T,bw=bw,robust=robust,record=rec,candidates=candidates)
            policies.append(old);write('phase_policies.json',policies)
        pair.append(old['record'])
      if any(p is None for p in pair):
          results.append(dict(scale=scale,T=T,bw=bw,status='no feasible candidate found',region=['unresolved']*len(SIGMAS)))
          write('phase_risks.json',results);continue
      errors=[];diagnostics=[]
      for rec in pair:
          values,diag=batch_errors(rec,delta_values);errors.append(dict(zip(delta_values,values.tolist())));diagnostics.append(diag)
      def lookup(j,delta):return errors[j][round(float(delta),12)]
      risks=[[sum(w*lookup(j,s*z) for z,w in zip(nodes,weights)) for s in SIGMAS] for j in range(2)]
      r0=[lookup(j,0) for j in range(2)]
      curvature={str(h):[(lookup(j,h)+lookup(j,-h)-2*r0[j])/h**2 for j in range(2)] for h in [.002,.004]}
      fourth={str(h):[(lookup(j,2*h)-4*lookup(j,h)+6*r0[j]-4*lookup(j,-h)+lookup(j,-2*h))/h**4 for j in range(2)] for h in [.004,.008]}
      d0=r0[1]-r0[0];d2=curvature['0.004'][0]-curvature['0.004'][1]
      prediction=np.sqrt(6*d0/d2) if d0*d2>0 else None
      region=[];valid=[];residuals=[]
      for k,s in enumerate(SIGMAS):
          tol=max(5e-7,.005*min(risks[0][k],risks[1][k]));diff=risks[0][k]-risks[1][k]
          region.append('robust' if diff>tol else 'nominal' if diff < -tol else 'tie')
          approx=[r0[j]+s*s*curvature['0.004'][j]/6 for j in range(2)]
          res=[abs(approx[j]-risks[j][k]) for j in range(2)];residuals.append(res)
          valid.append(all(res[j]<=max(1e-7,.1*risks[j][k]) for j in range(2)))
      roots=[]
      for k in range(len(SIGMAS)-1):
          fa=risks[0][k]-risks[1][k];fb=risks[0][k+1]-risks[1][k+1]
          if fa*fb<0:
              def difference(s):
                  ds=[float(s*z) for z in nodes]
                  return float(np.dot(weights,batch_errors(pair[0],ds)[0]-batch_errors(pair[1],ds)[0]))
              root=brentq(difference,SIGMAS[k],SIGMAS[k+1],xtol=2e-5)
              roots.append(float(root))
      row=dict(scale=scale,T=T,bw=bw,status='evaluated',r0=r0,delta0=d0,delta2=d2,curvatures=curvature,
               fourth_derivative_estimates=fourth,predicted_sigma=float(prediction) if prediction is not None else None,
               direct_roots=roots,risks=risks,region=region,quadratic_valid=valid,quadratic_residual=residuals,
               delta_samples=delta_values,error_samples=errors if False else [list(e.values()) for e in errors],diagnostics=diagnostics)
      results.append(row);write('phase_risks.json',results)
      print(f'phase L/w={scale} T={T} b={bw}: {region}; roots={roots}',flush=True)

# Retune at each uncertainty value, instead of applying an already fixed robust waveform.
key=next(r for r in frozen if r['duration']==12 and r['bandwidth']==2)
nom=key['nominal_record'];fixed=key['robust_record'];retuned=[]
nn,ww=leggauss(3)
for sigma in [.005,.02,.08]:
    rec=optimize(12,LREF,2,robust=True,start_coeff=nom['coeff'],maxiter=60,
                 training_scenarios_override=[(float(1+sigma*z),2.,0.) for z in nn],training_weights=ww.tolist(),
                 propagation_budget=300,record_trace=True)
    n9,w9=leggauss(9);ds=(sigma*n9).tolist()
    er=[float(np.dot(w9,batch_errors(r,ds,n=1024,steps=2400)[0])/2) for r in [nom,fixed,rec]]
    retuned.append(dict(sigma=sigma,risks_nominal_fixed_retuned=er,record=rec))
    write('retuned_policies.json',retuned);print(f'retuned sigma={sigma}: {er}',flush=True)
