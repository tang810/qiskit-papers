"""Refine the observed crossover independently in quadrature and dynamics."""
from boundary_core import *
from numpy.polynomial.legendre import leggauss
from numpy.polynomial.hermite import hermgauss
from scipy.optimize import brentq

primary=json.loads((OUT/'strategy_switches.json').read_text())[0]
pair=[primary['nominal_record'],primary['robust_record']];cache={}
def error(j,delta):
    key=(j,round(float(delta),12))
    if key not in cache:cache[key]=evaluate(pair[j],ratio=1+delta,n=1536,steps=4800)['error']
    return cache[key]
def risk(j,sigma,normal=False):
    if normal:
        nodes,weights=hermgauss(9);nodes=nodes*np.sqrt(2);weights=weights/np.sqrt(np.pi)
    else:nodes,weights=leggauss(9);weights=weights/2
    return sum(w*error(j,sigma*x) for x,w in zip(nodes,weights))
root=brentq(lambda sig:risk(0,sig)-risk(1,sig),.008,.016,xtol=2e-7)
normalroot=brentq(lambda sig:risk(0,sig,True)-risk(1,sig,True),.004,.01,xtol=2e-7)
comparison=[]
for fraction in [.5,1.,2.]:
    comparison.append(dict(uniform_halfwidth=root*fraction,nominal_risk=risk(0,root*fraction),robust_risk=risk(1,root*fraction)))
result=dict(uniform_sigma_refined=root,uniform_sigma_original=primary['roots'][0]['sigma'],
            root_relative_change=abs(root-primary['roots'][0]['sigma'])/root,
            normal_standard_deviation_refined=normalroot,uniform_standard_deviation=root/np.sqrt(3),
            variance_matched_distribution_difference=abs(normalroot-root/np.sqrt(3))/normalroot,
            grid=dict(n=1536,steps=4800),comparison=comparison,
            limitations='Fixed selected waveforms; static depth uncertainty; this is a conditional risk crossover, not a universal phase transition')
save('switch_independent_validation.json',result);print(json.dumps(result,indent=2))
