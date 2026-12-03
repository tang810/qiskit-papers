import unittest
import numpy as np
from controls import trajectory
from solver import harmonic_exact,thermal_weights
from hardware import execute

class PhysicsTests(unittest.TestCase):
    def test_endpoints(self):
        for kind in ['minimum_jerk','sta']:
            np.testing.assert_allclose(trajectory(np.array([0.,12.]),12,8,kind),[0,8],atol=2e-10)
            for d in [1,2]:
                np.testing.assert_allclose(trajectory(np.array([0.,12.]),12,8,kind,d),0,atol=2e-9)
    def test_sta_excitation(self):
        t=np.linspace(0,12,24001)
        q=execute(t,trajectory(t,12,8,'sta'))
        n,_=harmonic_exact(q,t[1]-t[0],destination=8)
        self.assertLess(n,1e-10)
    def test_actuator_step(self):
        t=np.linspace(0,1,1001)
        cmd=np.ones(1001);cmd[0]=0
        q=execute(t,cmd,2)
        self.assertGreater(q[-1],.85)
        self.assertLess(q[-1],.87)
    def test_thermal_normalization(self):
        self.assertAlmostEqual(thermal_weights(np.arange(10.),.5).sum(),1.)
    def test_stationary_harmonic(self):
        n,f=harmonic_exact(np.zeros(100),.01,destination=0)
        self.assertEqual(n,0);self.assertEqual(f,1)

if __name__=='__main__':unittest.main()
