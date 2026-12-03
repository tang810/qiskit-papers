"""Scenario actuator, NOT a calibrated model of a particular AOD or galvo."""
import numpy as np
from scipy.signal import lfilter

def execute(t, qcmd, bandwidth=np.inf, delay=0., sample_period=0., quantum=0.):
    dt = t[1]-t[0]
    source = t[:-1] + dt/2 - delay
    if sample_period:
        source = np.floor(source/sample_period)*sample_period
    target = np.interp(source, t, qcmd, left=qcmd[0], right=qcmd[-1])
    if quantum:
        target = np.round(target/quantum)*quantum
    if np.isinf(bandwidth):
        return target
    # dq/dtau = bandwidth*(input-q); bandwidth=2*pi*fc/omega0.
    a = np.exp(-bandwidth*dt)
    endpoint, _ = lfilter([1-a], [1, -a], target, zi=[a*qcmd[0]])
    start = np.r_[qcmd[0], endpoint[:-1]]
    return target+(start-target)*np.exp(-bandwidth*dt/2)

def audit(t, q, distance, duration):
    dt=t[1]-t[0]
    v=np.gradient(q,dt,edge_order=2)
    a=np.gradient(v,dt,edge_order=2)
    return dict(position_min=float(q.min()), position_max=float(q.max()),
                velocity_max=float(abs(v).max()), acceleration_max=float(abs(a).max()),
                feasible=bool(q.min() >= -.2*distance-1e-7 and q.max() <= 1.2*distance+1e-7
                              and abs(v).max() <= 4*distance/duration+1e-6
                              and abs(a).max() <= 30*distance/duration**2+1e-6))
