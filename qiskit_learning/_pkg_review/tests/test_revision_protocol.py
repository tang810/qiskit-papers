import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'experiments'))
from revision_core import *

class RevisionProtocolTests(unittest.TestCase):
    def test_batched_dynamics_matches_scalar_reference(self):
        rec=record_from_coeff(12,LREF,2,'poly',[0,0,0,0,0,0])
        errors,diag=batch_errors(rec,[-.02,.03],n=512,steps=800)
        for index,delta in enumerate([-.02,.03]):
            reference=evaluate(rec,n=512,steps=800,ratio=1+delta)
            self.assertLess(abs(errors[index]-reference['error']),2e-10)

    def test_strict_forward_adjoint_budget(self):
        rec=optimize(12,LREF,2,robust=True,propagation_budget=36,record_trace=True,n=256,steps=200,maxiter=100)
        self.assertLessEqual(rec['propagation_sweeps'],36)
        self.assertEqual(rec['propagation_sweeps'],6*rec['objective_calls'])
        retained=[p['best_loss'] for p in rec['trace'] if p['best_loss'] is not None]
        self.assertTrue(all(a>=b for a,b in zip(retained[:-1],retained[1:])))

if __name__=='__main__':unittest.main()
