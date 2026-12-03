"""Independent root/quadrature checks across the expanded parameter map."""
from revision_core import *
from numpy.polynomial.legendre import leggauss
from scipy.optimize import brentq
policies=json.loads((REV/'phase_policies.json').read_text());risks=json.loads((REV/'phase_risks.json').read_text())
path=REV/'phase_root_validation.json';checks=json.loads(path.read_text()) if path.exists() else []
for scale,T,bw in [(.5,12.,2.),(.5,16.,.5),(1.,12.,2.),(1.,16.,4.),(2.,12.,2.),(2.,16.,4.)]:
    if any(r['scale']==scale and r['T']==T and r['bw']==bw for r in checks):continue
    row=next((r for r in risks if r['scale']==scale and r['T']==T and r['bw']==bw and r.get('direct_roots')),None)
    if row is None:continue
    root=row['direct_roots'][0]
    pair=[next(r['record'] for r in policies if r['scale']==scale and r['T']==T and r['bw']==bw and r['robust']==robust) for robust in [False,True]]
    def difference(sig,order=11):
        nodes,w=leggauss(order);ds=(sig*nodes).tolist()
        return float(np.dot(w,batch_errors(pair[0],ds,n=1024,steps=2400)[0]-batch_errors(pair[1],ds,n=1024,steps=2400)[0])/2)
    lo=max(0,.8*root);hi=min(.2,1.2*root)
    if difference(lo)*difference(hi)<0:
        refined=brentq(difference,lo,hi,xtol=2e-6)
        checks.append(dict(scale=scale,T=T,bw=bw,coarse_root=root,refined_root=refined,relative_shift=abs(root-refined)/refined,
                            quadrature_difference=abs(difference(refined,7)-difference(refined,15)),n=1024,steps=2400,
                            prediction=row['predicted_sigma'],prediction_relative_error=abs(row['predicted_sigma']-refined)/refined if row['predicted_sigma'] else None))
        write('phase_root_validation.json',checks);print(f'verified root L/w={scale} T={T} b={bw}: {refined}',flush=True)
