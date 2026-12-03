# Derivations and limits

## Harmonic spectral response (established result; not claimed novel)

With stationary initial center and velocity, xc(T)=ω∫sin[ω(T-t)]q(t)dt and vc(T)=ω²∫cos[ω(T-t)]q(t)dt. Thus nex=ω|∫ω exp[iω(T-t)]q(t)dt-iL|²/2 in a0 units when ω denotes ω/ω0. For stationary trap endpoints, integration by parts yields nex=m/(2ℏω)|∫q''(t)exp(-iωt)dt|². See Guéry-Odelin and Muga (2014). The endpoint form remains safer when the filtered trap has residual displacement or velocity.

For a first-order actuator, qact=qcmd-qcmd'/b+qcmd''/b²+… away from startup transients, b=2πfc. The leading change in the excitation amplitude is the linear response to -qcmd'/b. This is a local expansion for sufficiently smooth commands and bT≫1, not a universal boundary. A numerical equality of two selected waveforms is an algorithm-specific crossover, not an intrinsic phase transition. No new universal criterion is established yet.

## Rest-to-rest classical kinematic bound

If the actual transported coordinate obeys |v|≤vmax, |a|≤amax and v(0)=v(T)=0, the maximum displacement is amax*T²/4 for T≤2vmax/amax, and vmax*T-vmax²/amax otherwise. Therefore T≥2sqrt(L/amax) for L≤vmax²/amax; otherwise T≥L/vmax+vmax/amax. This bound constrains that classical coordinate only. A bound on a trap center is not automatically a bound on a quantum wavepacket. Command-relative limits proportional to 1/T or 1/T² cannot be used as fixed physical hardware limits to infer Tmin.

## Maximum Gaussian restoring force

|F(x)|=(4U0/w²)|x-q|exp[-2(x-q)²/w²] reaches Fmax=2U0 exp(-1/2)/w at |x-q|=w/2. For constant U0 and a state under this potential, Ehrenfest implies |d²<x>/dt²|≤Fmax/m. If initial and final mean velocity are zero and the mean is displaced by L, T≥2sqrt(mL/Fmax). This is a necessary mean-trajectory bound, not a quantum speed limit for arbitrary fidelity targets: high overlap alone does not fix first moments in an unbounded Hilbert space. The disappearance of a comoving local minimum when |a|>Fmax/m is an instantaneous quasistatic criterion, not proof of zero finite-time survival.

## Scaling

With fixed trajectory shape and no actuator, harmonic nex is exactly quadratic in L/a0 at fixed ωT. Gaussian anharmonicity breaks that simple scaling as L/w and excursion/w change. A smooth trajectory with zero endpoint velocity and acceleration generally has a large-ωT envelope nex=O[mL²/(ℏω⁵T⁶)] when endpoint jerk controls the leading term; coherent cancellation zeros prevent interpreting this envelope as monotone pointwise decay. This is an asymptotic statement, not a new discovery. Hardware hold, delay, quantization and frequency uncertainty can change the dominant term.

## Array extension (not simulated)

For independent equal per-atom success p, Pfull=p^N. With common random hardware parameter θ and conditional independence, Pfull=Eθ[p(θ)^N], not (Eθ p)^N. Neither expression follows from a survival marginal without a dependence model. Throughput should include loading, imaging, movement, settling and retry policy. No array-level improvement is claimed.
