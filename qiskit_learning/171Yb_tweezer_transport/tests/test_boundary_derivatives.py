import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'experiments'))
from boundary_core import *

class BoundaryPhysics(unittest.TestCase):
    def test_discrete_adjoint_after_filter(self):
        T=12.;t=np.linspace(0,T,401);base,B=design(t,T,LREF)
        c=np.array([.001,-.002,.003,0,0,0]);direction=np.array([.2,-.1,.3,.1,-.2,.1])
        q=execute(t,base+B@c,1.4,.12)
        QB=np.array([execute(t,B[:,j],1.4,.12) for j in range(6)]).T
        x,k,u,target=stationary(LREF,n=512)
        f,g=adjoint(q,T/400,x,k,u,target,PAR['depth'])
        eps=1e-6;v=QB@direction
        plus=adjoint(q+eps*v,T/400,x,k,u,target,PAR['depth'])[0]
        minus=adjoint(q-eps*v,T/400,x,k,u,target,PAR['depth'])[0]
        self.assertLess(abs(g@v-(plus-minus)/(2*eps)),2e-7)

    def test_2014_design_frequency_zeros(self):
        T=16.;t=np.linspace(0,T,16001);p=fourier_polynomial(T,LREF,2)
        q=execute(t,p(t/T),2)
        for om in [.94,1.06]:
            self.assertLess(harmonic_exact(q,T/16000,om,LREF)[0],1e-6)

if __name__=='__main__':unittest.main()
