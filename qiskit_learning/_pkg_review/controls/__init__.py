"""Smooth command waveforms; all times and positions are dimensionless."""
import numpy as np
from numpy.polynomial import Polynomial as P

MJ = P([0, 0, 0, 10, -15, 6])
SMOOTH9 = P([0, 0, 0, 0, 0, 126, -420, 540, -315, 70])

def trajectory(t, duration, distance, kind='minimum_jerk', derivative=0):
    s = np.clip(np.asarray(t) / duration, 0, 1)
    if kind == 'minimum_jerk':
        p = MJ
    elif kind == 'sta':
        # qc'' + (qc-qtrap)=0 at nominal omega=1.
        # Degree nine gives zero physical qtrap velocity AND acceleration at ends.
        p = SMOOTH9 + SMOOTH9.deriv(2) / duration**2
    else:
        raise ValueError(kind)
    out = distance * p.deriv(derivative)(s) / duration**derivative
    if derivative:
        out = np.where((np.asarray(t) < 0) | (np.asarray(t) > duration), 0, out)
    return out

def basis(s, n=6, derivative=0):
    """Corrections vanish with their first two derivatives at both ends."""
    envelope = P([0, 0, 0, 64, -192, 192, -64])
    return np.array([(envelope * P([-1, 2])**k).deriv(derivative)(s)
                     for k in range(n)]).T

def command(t, duration, distance, coeff=None, kind='minimum_jerk'):
    q = trajectory(t, duration, distance, kind)
    if coeff is not None:
        q = q + distance * basis(np.asarray(t)/duration, len(coeff)) @ coeff
    return q
