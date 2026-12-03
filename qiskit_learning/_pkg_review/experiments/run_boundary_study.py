"""Frozen finite-domain study: fixed hardware constraints, separate nominal/robust optima."""
from boundary_core import *
import datetime

config=dict(version=2,date='2026-10-29',durations=[5.,6.,8.,10.,12.,16.],bandwidths=[.5,1.,2.,4.],
            distance=LREF,physical_constraints=dict(vmax=VMAX,amax=AMAX,qmin=-.2*LREF,qmax=2.2*LREF),
            train='[(depth=1,b,delay=0),(.9,.8b,.12),(1.1,1.2b,0)]',
            primary_objective='mean ground-state infidelity; same objective within each nominal/robust comparison',
            optimizer=dict(maxiter=45,ftol=1e-10,ncoeff=6,n=768,steps=900),
            initialization_policy='First start zero; second small_random at (8,1),(8,2),(12,1),(12,2), harmonic warm start elsewhere. Frozen historical study design.',
            scope='Finite-domain achieved frontier; local nonconvergence is never labeled impossible',
            published_adapters='Separate common-setting experiments; not author optimized-waveform reproduction')
save('protocol.json',config)
path=OUT/'frontier_runs.json'
runs=json.loads(path.read_text()) if path.exists() else []
for bw in config['bandwidths']:
    for T in config['durations']:
        for robust in [False,True]:
            if any(r['duration']==T and r['bandwidth']==bw and r['robust']==robust and r['seed']==0 for r in runs):continue
            r=optimize(T,LREF,bw,robust=robust,maxiter=45)
            r['nominal_refined']=evaluate(r)
            r['training_refined']=[evaluate(r,ratio=ra,bandmult=band/bw,delay=d) for ra,band,d in scenarios(bw,robust)]
            runs.append(r);save('frontier_runs.json',runs)
            print(f'T={T:g} b={bw:g} robust={robust} error={r["nominal_refined"]["error"]:.3g} feasible={r["audit"]["feasible"]} converged={r["success"]}',flush=True)
# Independent starts at the key short-duration and crossover settings.
for T,bw in [(T,bw) for bw in config['bandwidths'] for T in config['durations']]:
    for robust in [False,True]:
        if any(r['duration']==T and r['bandwidth']==bw and r['robust']==robust and r['seed']==1 for r in runs):continue
        mode='small_random' if (T,bw) in [(8.,1.),(8.,2.),(12.,1.),(12.,2.)] else 'harmonic'
        r=optimize(T,LREF,bw,robust=robust,seed=1,maxiter=60,start_mode=mode)
        r['nominal_refined']=evaluate(r);r['training_refined']=[evaluate(r,ratio=ra,bandmult=band/bw,delay=d) for ra,band,d in scenarios(bw,robust)]
        runs.append(r);save('frontier_runs.json',runs);print(f'independent start T={T} b={bw} robust={robust}',flush=True)
