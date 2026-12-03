"""Bernstein convex-hull enclosure of all polynomial command derivatives.

Analytic enclosure principle, conservative floating-point guard; not directed-rounding interval arithmetic.
"""
from boundary_core import *

def bernstein(poly):
    a=poly.coef;degree=len(a)-1
    return np.array([sum(a[i]*math.comb(k,i)/math.comb(degree,i) for i in range(k+1)) for k in range(degree+1)])

def enclose(b,lo,hi,guard,depth=0):
    if b.min()-guard>=lo and b.max()+guard<=hi:return True,float(b.min()-guard),float(b.max()+guard),depth
    if depth>=14:return False,float(b.min()-guard),float(b.max()+guard),depth
    triangle=[b]
    while len(triangle[-1])>1:triangle.append((triangle[-1][:-1]+triangle[-1][1:])/2)
    left=np.array([r[0] for r in triangle]);right=np.array([r[-1] for r in triangle[::-1]])
    a=enclose(left,lo,hi,guard,depth+1);c=enclose(right,lo,hi,guard,depth+1)
    return a[0] and c[0],min(a[1],c[1]),max(a[2],c[2]),max(a[3],c[3])

rows=[]
records=json.loads((OUT/'frontier_runs.json').read_text())+json.loads((OUT/'frontier_refined_runs.json').read_text())
for rec in records:
    T,L=rec['duration'],rec['distance'];base,B=polys(T,L)
    q=base
    for c,p in zip(rec['coeff'],B):q=q+c*p
    output=[]
    for j,(lo,hi) in enumerate([(-.2*LREF,2.2*LREF),(-VMAX,VMAX),(-AMAX,AMAX)]):
        p=q.deriv(j)/T**j;guard=5e-10*(1+abs(p.coef).sum())
        ok,mn,mx,depth=enclose(bernstein(p),lo,hi,guard)
        output.append(dict(derivative=j,enclosed=ok,minimum_enclosure=mn,maximum_enclosure=mx,guard=guard,subdivision_depth=depth))
    rows.append(dict(duration=T,bandwidth=rec['bandwidth'],robust=rec['robust'],seed=rec['seed'],all_enclosed=all(r['enclosed'] for r in output),derivatives=output))
save('continuous_control_audit.json',rows)
print(json.dumps(dict(controls=len(rows),all_enclosed=all(r['all_enclosed'] for r in rows),failures=[{k:r[k] for k in ['duration','bandwidth','robust','seed']} for r in rows if not r['all_enclosed']]),indent=2))
