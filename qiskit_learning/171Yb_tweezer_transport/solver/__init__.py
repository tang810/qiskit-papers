"""Fourier spectral stationary Hamiltonian and unitary Strang propagation.

Units: x/a0, omega0*t, E/(hbar*omega0); a0=sqrt(hbar/(m*omega0)).
States use Euclidean normalization (sqrt(dx) absorbed).
"""
import numpy as np
from scipy.fft import fft, ifft, fftfreq
from scipy.sparse.linalg import LinearOperator, eigsh

def grid(distance, n=1024, margin=20.):
    x=np.linspace(-margin, distance+margin, n, endpoint=False)
    k=2*np.pi*fftfreq(n, x[1]-x[0])
    return x,k

def potential(x, center, depth, waist, model='gaussian'):
    if model=='harmonic':
        return .5*(x-center)**2
    return -depth*np.exp(-2*((x-center)/waist)**2)

def spectrum(x,k,depth,waist,center=0.,count=12,model='gaussian'):
    v=potential(x,center,depth,waist,model)
    def mv(y): return ifft(.5*k*k*fft(y)).real+v*y
    op=LinearOperator((len(x),len(x)),matvec=mv,dtype=np.float64)
    e,u=eigsh(op,k=count,which='SA',tol=1e-11,v0=np.exp(-.5*(x-center)**2))
    order=np.argsort(e)
    return e[order],u[:,order].astype(complex)

def translate(states,k,distance):
    return ifft(fft(states,axis=0)*np.exp(-1j*k*distance)[:,None],axis=0)

def propagate(states,x,k,q,dt,depth,waist,model='gaussian',absorber=False):
    psi=np.array(states,complex,copy=True)
    if psi.ndim==1: psi=psi[:,None]
    kinetic=np.exp(-.5j*k*k*dt)[:,None]
    max_edge=0.
    mask=np.ones(len(x))
    edge=(x<x[0]+3)|(x>x[-1]-3)
    if absorber:
        d=np.maximum(0,3-np.minimum(x-x[0],x[-1]-x))
        mask=np.exp(-dt*d*d)
    for j,center in enumerate(q):
        v=potential(x,center,depth,waist,model)
        phase=np.exp(-.5j*dt*v)[:,None]
        psi=phase*ifft(kinetic*fft(phase*psi,axis=0),axis=0)
        psi*=mask[:,None]
        if j%50==0 or j==len(q)-1:
            max_edge=max(max_edge,float(np.sum(abs(psi[edge])**2,axis=0).max()))
    return psi,dict(norm=np.sum(abs(psi)**2,axis=0).tolist(),max_edge_population=max_edge,
                    absorbed_probability=(1-np.sum(abs(psi)**2,axis=0)).tolist())

def thermal_weights(energies,temperature):
    # Conditional ensemble on the supplied bound spectrum, not free-space canonical equilibrium.
    z=np.exp(-(energies-energies[0])/temperature) if temperature>0 else np.r_[1.,np.zeros(len(energies)-1)]
    return z/z.sum()

def metrics(psi,target,energies,weights):
    overlap=abs(target.conj().T@psi)**2
    return dict(ground_fidelity=float(overlap[0,0]),
                state_preserving_fidelity=float(weights@np.diag(overlap)[:len(weights)]),
                bound_survival=float(weights@overlap.sum(axis=0)),
                mean_norm=float(weights@np.sum(abs(psi)**2,axis=0)))

def harmonic_exact(q,dt,omega=1.,destination=0.):
    # Exact response to piecewise-constant midpoint potential, no differentiation of q.
    phase=omega*(len(q)-np.arange(len(q))-.5)*dt
    z=2*np.sin(omega*dt/2)*np.sum(q*np.exp(1j*phase))
    xc=z.imag
    vc=omega*z.real
    n=(omega*(xc-destination)**2+vc*vc/omega)/2
    return float(n),float(np.exp(-n))
