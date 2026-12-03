# Unified model and assumptions

All numerical results are simulations, not experimental measurements. The current scope is one translational degree of freedom of a neutral 171Yb atom. Internal states and decoherence are absent.

H=p²/(2m)-U0 exp[-2(x-qact)²/w²]. Its harmonic curvature is mω0²=4U0/w². The comparison harmonic model is p²/(2m)+mω0²(x-qact)²/2. Constant Gaussian offset has no effect on fidelity.

Define a0=sqrt(ℏ/(mω0)), ξ=x/a0, τ=ω0t, D=U0/(ℏω0), W=w/a0. Then H/(ℏω0)=-∂ξ²/2-D exp[-2(ξ-Q)²/W²], W²=4D. Independent useful groups include ω0T, L/w, kBTatom/U0, 2πfc/ω0, fcT, delay/T, sample_period/T and Δq/w. Species substitution at identical dimensionless parameters is not a new effect.

## Command and actuator

The command qcmd is smooth. The scenario actuator obeys dqact/dt=2πfc(qin(t-delay)-qact). qin may be sampled with zero-order hold and quantized. It is a one-pole illustrative response, not the measured transfer function of the Science apparatus. AOD array generation and galvo translation must be calibrated separately before claiming apparatus predictions. qact is continuous, but filtered endpoint position need not equal L at T. We evaluate against the trap centered at the requested destination L, deliberately counting endpoint lag. Terminal settling is not free: any settling interval must be added to total duration.

Optimization uses analog command position in [-0.2L,1.2L], |v|≤4L/T, |a|≤30L/T². The constraints are checked on 401 collocation points and audited on denser grids; these are not mathematically certified continuous-time bounds. The zero-order-hold digital word has jumps; its discrete differences are not analog instantaneous velocity. Actual actuator derivatives require separate audit.

## States and distinct observables

Ground state: lowest stationary eigenfunction. Bound-conditioned thermal state: ρ0=Σ pn|n,0><n,0|, pn∝exp[-(En-E0)/(kBTatom)] on En<0. The finite-depth potential does not admit a normalized free-space canonical equilibrium including continuum; conditioning on trapped atoms is essential.

F0=|<0,L|U|0,0>|² is ground-state preservation. Fsame=Σpn|<n,L|U|n,0>|² is population-weighted same-state preservation, not general mixed-state Uhlmann fidelity. Sbound=Tr(Pbound,L ρT) is instantaneous final bound population. It differs from survival after release-recapture or hold, and does not determine internal coherence. Norm loss under an absorber is numerical flux removal, not automatically experimental loss. Fourier periodic boundaries are used; edge population and enlarged-domain checks are required.

Residual energy is measured relative to final ground energy; mean excitation number is used only in the harmonic model. For an initial ground state, harmonic F0=exp(-nex), nex=m[ω(xc-L)²+vc²/ω]/(2ℏ). The classical center obeys xc''+ω²(xc-qact)=0. The code evaluates the exact forced-oscillator response for each piecewise-constant propagation substep, independent of FFT.

## STA and objectives

The auxiliary center qc=L(126s⁵-420s⁶+540s⁷-315s⁸+70s⁹), s=t/T. With constant nominal ω, qSTA=qc+qc''/ω². Derivatives through fourth order of qc vanish at endpoints so physical qSTA starts and ends with zero velocity and acceleration. This construction is exact for a harmonic trap only, before actuator distortion. Using the familiar quintic auxiliary path would not give zero physical trap velocity at endpoints.

Nominal surrogate minimizes nex at nominal actuator/frequency. Robust surrogate minimizes ensemble mean nex (quadratic and unsaturated, avoiding vanishing gradients when F≈0). Full Gaussian refinement minimizes mean (1-F0) over explicit static scenarios. All are finite-dimensional local searches, not proofs of global optimality. Holdout mean error, upper-tail conditional mean and worst sampled error must be labeled sample statistics; sample maximum is not a worst-case guarantee.
