"""Additional achieved points and independent fixed-waveform refinement.

Failed searches do not supply lower bounds. Never interpolate them as impossibility.
"""
from boundary_core import *
path=OUT/'frontier_refined_runs.json';rows=json.loads(path.read_text()) if path.exists() else []
for bw in [.5,1.,2.,4.]:
    for T in [7.,7.5,9.]:
        if any(r['duration']==T and r['bandwidth']==bw for r in rows):continue
        candidates=[optimize(T,LREF,bw,seed=s,maxiter=55) for s in [0,1]]
        best=dict(min((r for r in candidates if r['audit']['feasible']),key=lambda r:r['objective']))
        best['all_start_logs']=candidates;best['nominal_refined']=evaluate(best,steps=4800,n=1536)
        best['training_refined']=[best['nominal_refined']]
        rows.append(best);save('frontier_refined_runs.json',rows)
        print(f'refined frontier T={T} b={bw} error={best["nominal_refined"]["error"]:.5g}',flush=True)
old=json.loads((OUT/'frontier_runs.json').read_text());verification=[]
for bw in [.5,1,2,4]:
    for T in [8.,10.,12.]:
        rr=[r for r in old if r['duration']==T and r['bandwidth']==bw and not r['robust'] and r['audit']['feasible']]
        best=min(rr,key=lambda r:r['objective']);fine=evaluate(best,n=1536,steps=4800)
        verification.append(dict(duration=T,bandwidth=bw,original=best['nominal_refined'],refined=fine,
                                  absolute_error_change=abs(fine['error']-best['nominal_refined']['error'])))
save('frontier_grid_verification.json',verification)
