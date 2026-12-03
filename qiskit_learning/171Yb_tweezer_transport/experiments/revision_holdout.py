"""Prospective task holdouts. Freeze local predictions BEFORE broad-risk validation.

Inputs were chosen off the original grid before computing their controls/risks.
This tests the local criterion at new tasks, not parameter-only interpolation.
"""
from revision_core import *
from numpy.polynomial.legendre import leggauss
from scipy.optimize import brentq
from datetime import datetime,timezone

TASKS=[(.75,12.,2.),(1.25,14.,3.),(.75,8.,1.5)]
path=REV/'holdout_predictions.json'
predictions=json.loads(path.read_text()) if path.exists() else []
for scale,T,bw in TASKS:
    if any(r['scale']==scale and r['T']==T and r['bw']==bw for r in predictions):continue
    pair=[];candidates=[]
    for robust in [False,True]:
        rr=[optimize(T,LREF*scale,bw,robust=robust,seed=seed,maxiter=45) for seed in [0,1]]
        candidates.append(rr);feasible=[r for r in rr if r['audit']['feasible']]
        if not feasible:raise RuntimeError('No feasible holdout pair; preserve task and report unresolved')
        pair.append(min(feasible,key=lambda r:r['objective']))
    ds=[0.,-.002,.002,-.004,.004,-.008,.008]
    errors=[batch_errors(rec,ds,n=1024,steps=2400)[0] for rec in pair]
    d0=float(errors[1][0]-errors[0][0]);estimates=[]
    for k,h in [(1,.002),(3,.004)]:
        curv=[(a[k]+a[k+1]-2*a[0])/h**2 for a in errors]
        d2=float(curv[0]-curv[1]);estimates.append(dict(h=h,delta2=d2,sigma=float(np.sqrt(6*d0/d2)) if d0*d2>0 else None))
    positive=d0>0 and all(e['delta2']>0 for e in estimates)
    root=estimates[1]['sigma'] if positive else None
    interval=[.9*min(e['sigma'] for e in estimates),1.1*max(e['sigma'] for e in estimates)] if positive else None
    prediction=dict(scale=scale,T=T,bw=bw,controls=pair,candidates=candidates,
        created_utc=datetime.now(timezone.utc).isoformat(),delta0=d0,local_depth_offsets=ds,
        local_errors=[a.tolist() for a in errors],estimates=estimates,predicted_root=root,
        forecast='N to R crossing' if positive else 'No local N to R crossing',
        prospective_search_bracket=interval,
        bracket_definition='Heuristic 10% envelope of the two finite-difference predictions; not a confidence/certified interval',
        no_crossing_scope='Only local depth behavior predicted; test through sigma=0.04 without extending a global claim')
    predictions.append(prediction);write('holdout_predictions.json',predictions)
    print('FROZEN prediction',scale,T,bw,prediction['forecast'],root,flush=True)

# All three forecasts are saved before any broad uncertainty integration begins.
from hashlib import sha256
fingerprint=sha256(path.read_bytes()).hexdigest()
out=REV/'holdout_validation.json';results=json.loads(out.read_text()) if out.exists() else []
for prediction in predictions:
    scale,T,bw=[prediction[k] for k in ['scale','T','bw']]
    if any(r['scale']==scale and r['T']==T and r['bw']==bw for r in results):continue
    pair=prediction['controls'];nodes,weights=leggauss(11);weights=weights/2
    def risks(sig,n=1024,steps=2400,order=11):
        z,w=leggauss(order)
        return [float(np.dot(w,batch_errors(rec,(sig*z).tolist(),n=n,steps=steps)[0])/2) for rec in pair]
    def difference(sig):
        v=risks(sig);return v[1]-v[0]
    scan=[0,.005,.01,.02,.04,.08,.12] if prediction['predicted_root'] else [0,.005,.01,.02,.04]
    curve=[dict(sigma=s,risks=risks(s)) for s in scan]
    roots=[]
    for a,b in zip(curve[:-1],curve[1:]):
        if (a['risks'][1]-a['risks'][0])*(b['risks'][1]-b['risks'][0])<0:
            roots.append(float(brentq(difference,a['sigma'],b['sigma'],xtol=1e-6)))
    root=roots[0] if roots else None;pred=prediction['predicted_root'];bracket=prediction['prospective_search_bracket']
    check=None
    if root:
        # Direct risk difference at the independently refined grid, then local root refinement.
        def fine(s):
            v=risks(s,n=1536,steps=4800,order=15);return v[1]-v[0]
        lo=.95*root;hi=1.05*root
        if fine(lo)*fine(hi)<0:
            refined=float(brentq(fine,lo,hi,xtol=1e-6))
            check=dict(root=refined,relative_shift=abs(refined-root)/refined,n=1536,steps=4800,quadrature_order=15)
    row=dict(scale=scale,T=T,bw=bw,prediction_file_sha256=fingerprint,curve=curve,direct_roots=roots,
        relative_prediction_error=abs(pred-root)/root if pred and root else None,
        root_in_prospective_bracket=bool(bracket[0]<=root<=bracket[1]) if root and bracket else None,
        refinement=check,scope='New task, fixed locally trained controls, depth-only iid uniform risk; not a global class prediction')
    results.append(row);write('holdout_validation.json',results)
    print('VALIDATED',scale,T,bw,'root',root,'relative error',row['relative_prediction_error'],flush=True)
