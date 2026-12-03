"""Matched-grid wall-time comparison on frozen controls; no new optimization."""
from revision_core import *
from scipy.optimize import brentq
from numpy.polynomial.legendre import leggauss
from time import perf_counter
import platform
pred=json.loads((REV/'holdout_predictions.json').read_text())[0]
pair=pred['controls'];z,w=leggauss(11);grid=[0,.005,.01,.02,.04,.08,.12]
def local():
    a=[batch_errors(r,pred['local_depth_offsets'],n=1024,steps=2400)[0] for r in pair]
    d0=a[1][0]-a[0][0];c=[(v[3]+v[4]-2*v[0])/.004**2 for v in a]
    return float(np.sqrt(6*d0/(c[0]-c[1])))
def scan():
    risks=[]
    for s in grid:risks.append([float(np.dot(w,batch_errors(r,(s*z).tolist(),n=1024,steps=2400)[0])/2) for r in pair])
    return risks
def solve(curve):
    def diff(s):
        v=[float(np.dot(w,batch_errors(r,(s*z).tolist(),n=1024,steps=2400)[0])/2) for r in pair]
        return v[1]-v[0]
    for k in range(len(grid)-1):
        if (curve[k][1]-curve[k][0])*(curve[k+1][1]-curve[k+1][0])<0:
            root,info=brentq(diff,grid[k],grid[k+1],xtol=1e-6,full_output=True)
            return float(root),info.function_calls
    return None,0
# Warm the stationary-state cache and FFT path identically; do not time this pass.
local();scan()
trials=[]
for trial in range(3):
    # Alternate ordering to reduce systematic order effects.
    data={}
    def run_local():
        t=perf_counter();data['prediction']=local();data['local_seconds']=perf_counter()-t
    def run_direct():
        t=perf_counter();curve=scan();data['scan_seconds']=perf_counter()-t
        t=perf_counter();root,calls=solve(curve);data.update(root=root,root_calls=calls,root_seconds=perf_counter()-t)
    if trial%2:run_direct();run_local()
    else:run_local();run_direct()
    trials.append(data);print(trial,data,flush=True)
row=dict(task=[pred[k] for k in ['scale','T','bw']],grid=dict(n=1024,steps=2400,quadrature=11),
    local_forward_trajectories=14,minimal_single_stencil_trajectories=6,
    scan_forward_trajectories=154,unique_scan_trajectories_if_reused=122,
    direct_root_extra_trajectories=[22*r['root_calls'] for r in trials],trials=trials,
    medians={k:float(np.median([r[k] for r in trials])) for k in ['local_seconds','scan_seconds','root_seconds']},
    environment=dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),processor=platform.processor()),
    scope='Retrospective matched-grid timing, warm cached eigenstates, includes command/setup and propagation; excludes common control training, cold eigensolver setup and independent finer-grid validation. Batched wall time is not proportional to trajectory counts.')
row['common_training_sweeps']=sum(r.get('propagation_sweeps',2*r['scenario_propagations']) for group in pred['candidates'] for r in group)
row['common_training_recorded_seconds']=sum(r['seconds'] for group in pred['candidates'] for r in group)
write('criterion_cost_benchmark.json',row)
