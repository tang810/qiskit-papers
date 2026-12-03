"""Frozen-waveform Gaussian risk crossings with a small-error predictive criterion."""
from boundary_core import *
from scipy.optimize import brentq
from numpy.polynomial.legendre import leggauss

def choose(T,bw,robust):
    frozen_path=ROOT/'configs/frozen_switch_controls.json'
    if frozen_path.exists():
        frozen=json.loads(frozen_path.read_text())
        row=next(r for r in frozen if r['duration']==T and r['bandwidth']==bw)
        return row['robust_record' if robust else 'nominal_record']
    rs=json.loads((OUT/'frontier_runs.json').read_text())
    rs=[r for r in rs if r['duration']==T and r['bandwidth']==bw and r['robust']==robust and r['audit']['feasible']]
    return min(rs,key=lambda r:np.mean([z['error'] for z in r['training_refined']]))

results=[]
for T,bw in [(12.,2.),(12.,1.),(8.,2.)]:
    pair=[choose(T,bw,False),choose(T,bw,True)];cache={}
    def err(which,delta,refined=False):
        key=(which,round(float(delta),12),refined)
        if key not in cache:
            cache[key]=evaluate(pair[which],ratio=1+delta,n=1024 if refined else 768,
                                steps=4800 if refined else 1800)['error']
        return cache[key]
    def risk(which,sigma,order=9):
        nodes,weights=leggauss(order)
        return float(sum(w*err(which,sigma*z) for z,w in zip(nodes,weights))/2)
    r0=[err(j,0) for j in range(2)];curvature={}
    for h in [.002,.004]:curvature[str(h)]=[(err(j,h)+err(j,-h)-2*r0[j])/h**2 for j in range(2)]
    den=curvature['0.002'][0]-curvature['0.002'][1]
    square=6*(r0[1]-r0[0])/den if den!=0 else -1
    prediction=float(np.sqrt(square)) if square>0 else None
    ss=[0,.002,.005,.01,.02,.04,.08,.12,.16];curve=[]
    for sigma in ss:curve.append(dict(sigma=sigma,nominal_risk=risk(0,sigma),robust_risk=risk(1,sigma)))
    roots=[]
    for a,b in zip(curve[:-1],curve[1:]):
        fa=a['nominal_risk']-a['robust_risk'];fb=b['nominal_risk']-b['robust_risk']
        if fa*fb<0:
            root=brentq(lambda sig:risk(0,sig)-risk(1,sig),a['sigma'],b['sigma'],xtol=2e-6)
            r9=[risk(j,root,9) for j in range(2)];r17=[risk(j,root,17) for j in range(2)]
            roots.append(dict(sigma=root,risk9=r9,risk17=r17,quadrature_error=max(abs(np.array(r9)-r17)),
                              prediction_relative_error=abs(prediction-root)/root if prediction else None))
    # Deterministic refined checks at the endpoints of a moderate error interval.
    refined=[dict(which=j,delta=d,coarse=err(j,d),refined=err(j,d,True)) for j in range(2) for d in [-.04,0,.04]]
    results.append(dict(duration=T,bandwidth=bw,uncertainty='depth multiplicative delta ~ Uniform[-sigma,sigma]; other errors fixed nominal',
                        nominal_record=pair[0],robust_record=pair[1],nominal_errors=r0,curvatures=curvature,
                        predicted_sigma=prediction,roots=roots,curve=curve,refined_checks=refined,
                        criterion='sigma_c^2=6*(r_R(0)-r_N(0))/(r_N_second-r_R_second); requires positive ratio and controlled O(sigma^4) remainder'))
    save('strategy_switches.json',results)
    print(f'T={T} b={bw}: predicted sigma={prediction}, roots={[x["sigma"] for x in roots]}',flush=True)
