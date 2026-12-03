# Strategy transitions and necessary/achievable boundaries

## A. Conditional risk crossover

Fix physical parameters, hardware, the two control waveforms and evaluation time before changing the uncertainty distribution. Let r_i(δ)=1-F_i(δ) for a multiplicative static depth error δ. Suppose r_i is C⁴ in [-σ,σ] and |r_i⁽⁴⁾|≤M_i there. For δ uniform on [-σ,σ], symmetry and Taylor's theorem give

R_i(σ)=r_i(0)+σ²r_i''(0)/6+ρ_i, |ρ_i|≤M_i σ⁴/120.

The nominal-minus-robust risk difference is -Δ0+σ²Δ2/6+ρ_N-ρ_R, where Δ0=r_R(0)-r_N(0), Δ2=r_N''(0)-r_R''(0). If Δ0>0 and Δ2>0, its leading root is σc=sqrt(6Δ0/Δ2). If Δ0>0 but Δ2≤0, this approximation predicts no positive local crossover. The statement is conditional: opposite signs, higher-order roots or larger uncertainties need direct integration.

To certify the sign at a chosen σ with such a derivative bound, the leading risk difference must exceed (M_N+M_R)σ⁴/120 in magnitude, plus numerical error. The current study does not rigorously enclose M_i; instead it checks two finite-difference scales, 9/17-point quadrature, refined dynamics and a variance-matched distribution. This is a validated approximate criterion, not a rigorously certified Taylor remainder interval.

For zero-mean Gaussian depth error of standard deviation s, the leading term is s²r_i''(0)/2, so sc=sqrt(2Δ0/Δ2). In the tested small-error regime, σc/sqrt(3) should match sc. The fourth-order term differs because the distributions have different fourth moments.

Actual frozen-waveform numbers at ω0T=12,b/ω0=2: Δ0≈6.76272e-5; Δ2≈2.99863. Predicted uniform halfwidth≈0.01163255; refined Gaussian dynamics gives 0.01163089. This is a method/setting-specific crossover. At b/ω0=1 the curvature difference has the other sign, and the tested interval has no crossover.

## B. Exact inverse feasibility for a specified target

For qact_dot=b(qcmd-qact), let a differentiable desired qd(t) begin at the actuator's initial position. The command qcmd=qd+qd_dot/b makes the tracking error obey e_dot=-b e, e(0)=0. Thus e=0 in the continuous, exactly known, delay-free model. Finite bandwidth does not alone imply irreducible excitation.

Write λ=1/b. For position, velocity and acceleration constraints, feasibility requires for every t and j=0,1,2:

lower_j ≤ qd⁽ʲ⁾(t)+λ qd⁽ʲ⁺¹⁾(t) ≤ upper_j.

Each inequality restricts λ to an interval or half-line. Their intersection with λ≥0 is therefore an interval, possibly empty. This provides a necessary and sufficient feasibility criterion for the prescribed inverse-compensated target, not for all trajectories. For polynomial qd, extrema occur at endpoints or roots of the next derivative, enabling continuous-time testing in exact arithmetic. Numerical roots carry floating-point tolerance; the present results are not interval-arithmetic certificates.

We use a degree-eleven smoothstep qc with its first five endpoint derivatives zero, qd=qc+qc_ddot/ω0². Then qcmd and its first two derivatives have the common stationary endpoints. The nine-degree reference is not silently reused with incompatible inverse-command endpoints.

## C. Fixed command kinematic bound

For any admissible command with q(0)=0,q(T)=L,v(0)=v(T)=0, |v|≤V and |a|≤A, integrating the largest possible speed envelope min(At,A(T-t),V) gives

T≥2sqrt(L/A), if L≤V²/A; otherwise T≥L/V+V/A.

For the frozen hardware limits and L=Lref, this gives ω0T≥4.6. This restricts commands even when the quantum dynamics is Gaussian. Unlike the pilot, V and A are fixed physical constants across T. A command lower bound is not automatically a bound on every imaginable quantum operation without these command requirements.

## D. Gaussian fidelity-only necessary bound

Consider H=p²/(2m)+V(x,t) on the line, with uniformly bounded force |∂xV|≤Fmax and an initial state with finite rms position X0=||xψ0|| and momentum P0=||pψ0||. In the Heisenberg picture:

x_H(T)=x+(T/m)p+(1/m)∫₀ᵀ(T-s)F_H(s) ds.

The operator-norm bound on force and the triangle inequality imply

||xψT||≤X0+(P0/m)T+Fmax T²/(2m).

Let the pure target be centered at L>0. For any R<L let ptarget(R) be its probability in [L-R,L+R]. If squared fidelity with that target is at least 1-ε, trace-distance contractivity under this two-outcome measurement gives pactual(R)≥ptarget(R)-sqrt(ε). Consequently

X0+(P0/m)T+Fmax T²/(2m) ≥ (L-R)sqrt(max(0,ptarget(R)-sqrt(ε))).

Solving this quadratic and maximizing the resulting lower bound over any chosen radii R provides a valid necessary time bound. No final mean velocity or mean position is inferred from fidelity. For the Gaussian well Fmax=2U0 exp(-1/2)/w. If depth changes, a uniform upper bound on depth is required instead. The proof is analytic; stationary moments/window probabilities in the numerical table have finite-grid accuracy. The bound is conservative and weaker than the command kinematic bound in the current task.

## E. Harmonic reachable-set support bound

For a harmonic oscillator with an initially stationary first-order actuator, the final (xc,vc) is ∫K(T-t)qcmd(t)dt, where at ω0=1:

Kx(r)=b/(b²+1)[exp(-br)-cos r+b sin r],
Kv(r)=b/(b²+1)[-b exp(-br)+sin r+b cos r].

Pointwise admissible command envelopes follow from fixed position, speed, acceleration and stationary endpoints. Dropping correlations between different times enlarges the reachable set. Its support in direction n is bounded above by ∫max(qlo(t)n·K,qhi(t)n·K)dt. Every positive support separation from target (L,0) lower-bounds its reachable Euclidean distance. Harmonic infidelity is at least 1-exp(-distance²/2). The code adds an a priori Lipschitz midpoint quadrature enclosure to the computed support; sampling a finite set of directions weakens, rather than invalidates, a separation lower bound. Floating-point roundoff is not interval-certified.

This construction is a harmonic-model bound only. It is never transferred to Gaussian fidelity. Some settings yield a zero bound, which means the relaxation is inconclusive.

## F. Achieved upper bounds and unresolved gap

Any independently verified, feasible Gaussian control reaching the target fidelity gives an upper bound on the minimum feasible time under the stated hardware model. A failed local optimization provides no lower bound. The report therefore gives [necessary time lower, achieved time upper] brackets and preserves nonconverged searches. The gap, continuum control-space optimum, correlated-noise frontier and all possible hardware models are not solved by the finite grid.
