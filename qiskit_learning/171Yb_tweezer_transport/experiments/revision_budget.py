"""P1: equal dynamics-sweep budgets, five independent starts, frozen tail-risk tests."""
from revision_core import *
rng=np.random.default_rng(20261102)
samples=np.column_stack([rng.uniform(-.1,.1,64),rng.uniform(.8,1.2,64),rng.uniform(0,.12,64)])
write('budget_test_scenarios.json',dict(seed=20261102,columns=['depth_delta','bandwidth_multiplier','delay_tau'],values=samples.tolist()))
path=REV/'budget_runs.json';rows=json.loads(path.read_text()) if path.exists() else []
for T in [8.,12.]:
  for family in ['poly','sinc','wang17']:
    for robust in [False,True]:
      for seed in range(5):
        if any(r['duration']==T and r['family']==family and r['robust']==robust and r['seed']==seed for r in rows):continue
        mode='zero' if seed==0 else 'harmonic' if seed==1 else 'random_feasible'
        r=optimize(T,LREF,2,family,robust,seed=seed,maxiter=120,propagation_budget=240,record_trace=True,start_mode=mode)
        if r['audit']['feasible']:
            er,diag=batch_errors(r,samples[:,0],bandwidth_multipliers=samples[:,1],delays=samples[:,2],n=768,steps=1600)
            r.update(test_errors=er.tolist(),test_statistics=tail_statistics(er),test_diagnostics=diag)
        rows.append(r);write('budget_runs.json',rows)
        print(f'budget T={T} family={family} robust={robust} seed={seed} sweeps={r["propagation_sweeps"]} mean={r.get("test_statistics",{}).get("mean")}',flush=True)

# Budget curves select a restart using training loss alone, then evaluate on held-out samples.
curves=[];summary=[]
for T in [8.,12.]:
  for family in ['poly','sinc','wang17']:
    for robust in [False,True]:
      group=[r for r in rows if r['duration']==T and r['family']==family and r['robust']==robust]
      valid=[r for r in group if r['audit']['feasible'] and 'test_statistics' in r]
      means=np.array([r['test_statistics']['mean'] for r in valid])
      summary.append(dict(T=T,family=family,robust=robust,starts=len(group),feasible=len(valid),
          best_mean=float(means.min()) if len(means) else None,median_mean=float(np.median(means)) if len(means) else None,
          failure_fraction_at_mean_error_001=float((means>.01).sum()+len(group)-len(valid))/len(group),
          optimizer_nonconvergence_fraction=float(sum(not r['success'] for r in group))/len(group),
          comment='Budget exhaustion is not a physics failure; performance failure is predeclared mean test error >0.01 or infeasibility'))
      for budget in [60,120,240]:
        eligible=[(p['loss'],r,p) for r in group for p in r['trace'] if p['sweeps']<=budget and p['feasible']]
        if not eligible:continue
        _,record,point=min(eligible,key=lambda z:z[0]);chosen=dict(record);chosen['coeff']=point['coeff']
        er,diag=batch_errors(chosen,samples[:,0],bandwidth_multipliers=samples[:,1],delays=samples[:,2],n=768,steps=1600)
        curves.append(dict(T=T,family=family,robust=robust,per_start_cap=budget,total_allocated_sweeps=5*budget,
                           actual_search_sweeps=sum(min(budget,r['propagation_sweeps']) for r in group),
                           chosen_seed=record['seed'],training_loss=point['loss'],statistics=tail_statistics(er),errors=er.tolist(),
                           test_diagnostics=diag,record=chosen))
        write('equal_budget_curves.json',curves)
write('multistart_summary.json',summary)
