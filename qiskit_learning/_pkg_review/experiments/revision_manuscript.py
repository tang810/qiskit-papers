"""Rewrite the three existing sources in place, preserving the verified bibliography."""
from revision_core import *
import re
paper=ROOT/'paper';original=(paper/'manuscript.tex').read_text(encoding='utf-8')
bib=re.search(r'\\begin\{thebibliography\}.*?\\end\{thebibliography\}',original,re.S).group(0)

MAIN=r'''\documentclass[11pt,a4paper]{article}
\usepackage[margin=24mm]{geometry}
\usepackage{amsmath,amssymb,graphicx,booktabs,longtable,hyperref}
\graphicspath{{../results/figures/}}
\title{Uncertainty-Induced Control Strategy Crossovers in Actuator-Constrained Optical-Tweezer Transport}
\author{}
\date{}
\begin{document}
\maketitle
\begin{abstract}
Reliable atom transport requires choosing controls that remain effective after actuator distortion and parameter uncertainty. We study this choice in a finite-depth Gaussian optical tweezer subject to fixed position, speed and acceleration constraints. A risk-curvature criterion relates the nominal cost of robustness to its reduction in sensitivity, and predicts conditional crossovers between fixed nominal and ensemble-trained waveforms. Gaussian quantum propagation gives policy-selection regions over three distances, three durations and four actuator bandwidths: 15 of the 32 admissible policy pairs exhibit a crossover within the tested uncertainty interval. At one common duration and bandwidth, the critical depth-error halfwidth changes from approximately 0.90\% to 1.16\% and 1.81\% as the distance increases. Fourth-order diagnostics delimit where the quadratic prediction is useful. Equal dynamics-sweep budgets, five initializations and independent mean and tail-risk tests reveal both advantages and counterexamples to ensemble training. Inverse-actuator feasibility and necessary/achieved time brackets complement the strategy maps. These results provide a quantitative, model-specific rule for choosing from executable transport policies and identify when direct propagation or uncertainty-specific retuning is required.
\end{abstract}

\section{Introduction}
Movable optical tweezers support programmable neutral-atom geometries, but a trajectory with excellent nominal fidelity need not remain reliable when the trap or actuator differs from its design model. The relevant decision is consequently not only how well a waveform performs at a single operating point, but which executable strategy should be selected for a known uncertainty level.

Invariant-based transport and frequency-domain robust protocols establish methods for suppressing residual harmonic excitation \cite{chen,guery}. Finite-temperature Gaussian optimization, transfer between static and moving traps, and noise-aware basis control extend this problem beyond ideal harmonic dynamics \cite{pagano,cicali,wang}. We build on these approaches by separating three issues: the risk crossover of already fixed waveforms, the result of reoptimizing controls for a new uncertainty level, and the feasibility of the command that actually drives the actuator.

Our contributions are a quantitative risk-selection criterion with an explicitly tested validity range; Gaussian policy-region maps under fixed hardware constraints; and resource-matched, multi-start comparisons that retain unfavorable outcomes and tail risk. Feasibility and time brackets support the interpretation without serving as the principal theoretical claim. The model is motivated by ytterbium tweezer operation \cite{li}, while remaining a local one-dimensional model study.

\section{Physical model and constraints}
We consider a single $^{171}$Yb atom in
\begin{equation}
 H(t)=\frac{p^2}{2m}-U_0(1+\delta)\exp\!\left[-\frac{2(x-q_{\rm act}(t))^2}{w^2}\right].
 \label{eq:hamiltonian}
\end{equation}
Here $\delta$ denotes a shot-static multiplicative depth error. Unless explicitly identified as a transport-only quench, the same error acts during initial-state preparation, throughout transport and in the final target spectrum. The initial ground state and translated target are therefore eigenstates of the same actual-depth well. The reference frequency and length are $\omega_0^2=4U_0/(mw^2)$ and $a_0=\sqrt{\hbar/(m\omega_0)}$. We write $\mathcal T=\omega_0T$ and $\beta=b/\omega_0$.

The smooth position command is distinct from its digital realization and the actual trap center:
\begin{equation}
 \dot q_{\rm act}=b\,[q_{\rm DAC}(t-t_d)-q_{\rm act}],\qquad
 q_{\rm DAC}(t)=Q_{\Delta q}\!\left[q_{\rm cmd}\!\left(\Delta t_s\left\lfloor t/\Delta t_s\right\rfloor\right)\right].
 \label{eq:actuator}
\end{equation}
The continuous unquantized limit is used for the primary strategy maps; sampling and quantization are evaluated separately. The initial actuator center is zero. Final fidelity is evaluated against the requested destination $L$ at the declared end time, so actuator lag is counted rather than removed by a free settling interval.

The command obeys $q_{\rm cmd}(0)=0$, $q_{\rm cmd}(T)=L$ and zero first and second endpoint derivatives. Across all primary tasks, fixed limits are
\begin{equation}
 -0.2L_{\rm ref}\le q_{\rm cmd}\le2.2L_{\rm ref},\quad
 |\dot q_{\rm cmd}|\le5.308111\,a_0\omega_0,\quad
 |\ddot q_{\rm cmd}|\le3.317569\,a_0\omega_0^2,
 \label{eq:constraints}
\end{equation}
with $L_{\rm ref}=0.7\,\mu$m. These limits do not scale with task duration or distance.

\begin{table}[ht]\centering\small
\caption{Parameter provenance. A quoted loading-stage depth is not a calibrated transport operating point.}\label{tab:parameters}
\begin{tabular}{lll}\toprule
Quantity & Reference value / scan & Classification\\\midrule
Mass & $170.9363302$ u & NIST tabulation \cite{nist}\\
$U_0/h$ & $1.94$ MHz & Literature loading setting \cite{li}\\
Waist $w$ & $0.7\,\mu$m & Model assumption\\
$L/w$ & $0.5,1,2$ & Numerical tasks\\
$\omega_0/(2\pi)$ & $30.60$ kHz & Derived from assumed $w$\\
$\mathcal T$ & $8,12,16$ (maps) & Numerical tasks\\
$\beta$ & $0.5,1,2,4$ & Assumed actuator scan\\
Depth halfwidth $\sigma$ & $0$--$0.12$ & Assumed static uncertainty\\
Thermal temperature & $0.2,2,10\,\mu$K & Conditional-state diagnostics\\
\bottomrule\end{tabular}
\end{table}
The cited apparatus uses crossed AODs for tweezer generation and a galvanometer for approximately $300\,\mu$m region-to-region translation. Our distances are $0.35$--$1.4\,\mu$m and the response in Eq.~\eqref{eq:actuator} is assumed. We do not identify local one-dimensional predictions with a reproduction of that galvo operation.

Ground-state fidelity is $F_0=|\langle\phi_{0,L}|\psi(T)\rangle|^2$, and loss of this fidelity is the primary risk. For thermal diagnostics we separately report $F_{\rm same}=\sum_np_n|\langle\phi_{n,L}|\psi_n(T)\rangle|^2$ and the final bound-subspace population $S_b$. They quantify different properties; neither measures internal-qubit coherence.
\begin{figure}[ht]\centering\includegraphics[width=\linewidth]{fig1.png}\caption{Model pipeline and example actuator lag. Device response parameters are scenario assumptions.}\label{fig:system}\end{figure}

\section{Benchmark and robust optimization}
\subsection{Executable controls and uncertainty ensembles}
The polynomial command family uses minimum jerk plus six endpoint-smooth corrections,
\begin{equation}
 q_{\rm cmd}=L(10s^3-15s^4+6s^5)+64L s^3(1-s)^3\sum_{k=0}^{5}c_k(2s-1)^k,\qquad s=t/T.
\end{equation}
Nominal training minimizes $1-F_0$ at reference depth and actuator parameters. Ensemble training minimizes its mean over three prescribed depth/bandwidth/delay scenarios, given independently of the later test data. These controls are then frozen while evaluating a depth-only distribution $\delta\sim\mathcal U[-\sigma,\sigma]$. Thus ensemble training against combined errors is not assumed to improve every single error sensitivity.

Two comparison families use six randomized Sinc functions and the 17-variable auxiliary/residual basis of Ref.~\cite{wang}, respectively. They share the same fixed-depth Hamiltonian, physical constraints and stationary command endpoints. The latter basis is adapted to those endpoints and uses a common wide coefficient safeguard. The Sinc experiment is a parameter-family adaptation, not a rerun of the full dCRAB procedure of Ref.~\cite{pagano}. Minimum-jerk, STA and a frequency-zero construction \cite{guery} supply additional baselines in the Supplementary Material (SM).

\subsection{Equal resource budgets, starts and risk metrics}
We count one forward or one adjoint time-evolution sweep as one dynamics-resource unit. For each family and training objective, five starts receive caps of 60, 120 or 240 units each. These are common total allowances of 300, 600 or 1200 units, rather than equal iteration counts. The same spatial/time grid is used within a task. Classical constraint handling and stationary eigensolver setup are excluded from this proxy and documented separately. A nominal objective costs two units per evaluation, whereas the three-scenario objective costs six. Feasible incumbents are retained when a budget is exhausted.

Restarts are selected using training loss only. Evaluation uses 64 new paired held-out depth, bandwidth and delay scenarios, independent of the earlier pilot sample. We report means, linear sample 95th percentiles, maximum sampled errors and empirical CVaR$_{.95}$. The latter integrates the upper 5\% of the empirical distribution using fractional boundary weight, not a rounded top-$k$ average. Five-start best/median scores, a declared mean-error failure target of 0.01, optimizer termination and bootstrap intervals are tabulated in the SM.

The equal-budget results in Fig.~\ref{fig:budget} do not give a single universally dominant family. At $\mathcal T=8$, the 17-variable adaptation has the smallest tested mean among these families, but the strategies still miss the 0.01 mean-error target. At $\mathcal T=12$, the Sinc ensemble adaptation attains a mean near $9.14\times10^{-4}$, compared with approximately $1.09\times10^{-3}$ for polynomial ensemble training at the largest allowance. These rankings describe the specified search and test protocol.

Mean improvement also need not improve the tail. At $\mathcal T=8$, polynomial ensemble training reduces mean error from approximately 0.0726 to 0.0708 while increasing the worst sampled error from 0.212 to 0.232. The CVaR comparison in the SM confirms this counterexample. A mean-risk objective alone is therefore insufficient to promise protection against unfavorable shots.
\begin{figure}[ht]\centering\includegraphics[width=\linewidth]{main2_budget.png}\caption{Equal allowed dynamics budgets, including five restart slots. Solid/dashed lines denote nominal/ensemble training; coefficients are selected by training loss before held-out evaluation. Early convergence can leave allowance unused.}\label{fig:budget}\end{figure}

\subsection{Pointwise numerical verification}
Stationary spectral eigenstates and midpoint Strang propagation are checked against a harmonic analytic solution and an independent adaptive integrator. An adjoint directional-derivative test includes the actuator chain. Fixed-control convergence is reported point by point rather than inferred from normalization. The SM contains 60 grid/time/domain rows for 12 tasks. For example, at $\mathcal T=12,\beta=2$, the error changes from about $6.958\times10^{-9}$ to $6.999\times10^{-9}$ on temporal refinement; its change must be compared with that particular error scale. New region boundaries receive six independent refinement checks, including a case where the quadratic theory fails. Noisy-region classification uses an explicit tie tolerance.

\input{boundary_results.tex}

\section{Discussion and conclusion}
The main outcome is a conditional strategy-selection rule. For a fixed executable policy library, a positive nominal robustness cost and a positive reduction in depth-error curvature can produce a quantitative crossover. The region maps show how that balance changes with actuator bandwidth, duration and distance. They also identify no-crossing regimes and settings where both choices have unacceptable mean error. Reoptimizing for each uncertainty value is a different task and can remove the crossover of the previously frozen pair.

Near the harmonic limit, a depth error changes the trap frequency and hence the phase cancellation on which fast transport relies. Actuator filtering and finite Gaussian depth alter both the residual nominal excitation and its sensitivity. Increasing distance also changes excursions relative to the waist and activates different command constraints. The competing changes in $\Delta_0$ and $\Delta_2$ explain why there is no single distance-independent threshold or monotone bandwidth ordering across the studied library.

Physical sensitivity limits extrapolation. Holding the controls and physical task fixed while reducing the assumed waist to $0.8w$ gives a depth-averaged error near 0.118 for the ensemble waveform but only 0.00181 for the nominal waveform. The primary ensemble did not protect against such a waist change. Explicit sampled/quantized realization likewise changes the risk (Fig.~\ref{fig:scope}). These are assumed hardware scenarios, not measured transfer functions.
\begin{figure}[ht]\centering\includegraphics[width=\linewidth]{main6_physical_scope.png}\caption{Independent depth/waist sensitivity and explicit sampled/quantized realization at fixed controls. The same physical time, distance and reference units are retained during sensitivity scans.}\label{fig:scope}\end{figure}

The time results are necessary/achieved performance brackets for the stated command task. Their unresolved gap is not a fundamental quantum speed limit. The primary risk is motional ground-state infidelity, not device survival, internal coherence or complete reloading throughput. Three-domain thermal checks improve the finite-box assessment but remain conditional one-dimensional trapped-state calculations. Correlated time-dependent noise and measured device response are outside the present model.

We conclude that uncertainty can change which executable transport policy is preferable, but the choice must account for approximation validity, computational resources and tail behavior. The combined region maps, retuning comparison and physical-sensitivity checks provide a reproducible basis for that decision.

\section*{Data and code availability}
Source, frozen controls, scenario seeds, failed searches and figure scripts accompany the manuscript. The main revision entry point is \texttt{experiments/reproduce\_major\_revision.py}; the earlier fixed-hardware study uses \texttt{experiments/reproduce\_boundary\_study.py}. The historical pilot remains available through \texttt{experiments/reproduce.py}. Tables in the SM give the numerical details needed to read the results independently of JSON files. Public external-data replay and its unresolved source-access issue are reported only as a technical audit in the SM, not as evidence of algorithmic superiority.
__BIB__
\end{document}
'''

BOUNDARY=r'''\section{Uncertainty-induced strategy crossovers}
\subsection{Criterion and its physical interpretation}
For fixed controls define $r_i(\delta)=1-F_{0,i}(\delta)$. If $r_i$ is four times differentiable and $|r_i^{(4)}|\le M_i$ on the uncertainty interval, symmetry gives
\begin{equation}
 R_i(\sigma)=r_i(0)+\frac{\sigma^2}{6}r_i''(0)+\rho_i,
 \qquad |\rho_i|\le\frac{M_i\sigma^4}{120}.
 \label{eq:riskexpansion}
\end{equation}
Let $\Delta_0=r_R(0)-r_N(0)$ be the nominal cost of the ensemble waveform and $\Delta_2=r_N''(0)-r_R''(0)$ its sensitivity reduction. If both are positive, the leading nominal-to-robust crossing is
\begin{equation}
 \sigma_c^2=6\Delta_0/\Delta_2.
 \label{eq:critical}
\end{equation}
At smaller uncertainty the nominal penalty dominates; at larger uncertainty reduced curvature can compensate it. Opposite or vanishing signs require direct evaluation rather than an assumed positive crossing. If both signs reverse, the possible crossing has the opposite direction. This argument compares selected waveforms, not globally optimized control classes.

The fourth-order term matters. We estimate local fourth derivatives at two finite-difference scales and compare quadratic risks directly with Gaussian quadrature over the tested interval. An empirical validity rule requires, for both controls, a risk error no larger than $\max(10^{-7},0.1R_i)$. This defines a numerical validity range, not a rigorous global enclosure of $M_i$. Moreover, small risk errors do not by themselves bound a root displacement when the risk-difference slope is small.

\subsection{Gaussian policy regions across time, bandwidth and distance}
We construct locally optimized policy pairs at $L/w=0.5,1,2$, $\mathcal T=8,12,16$ and $\beta=0.5,1,2,4$. Each pair is reoptimized for its physical task, then frozen while scanning the depth halfwidth. Thus physical-task adaptation is included, but the waveforms are not retuned at every $\sigma$ in this figure. Of 36 tasks, 32 yield feasible policy pairs; four searches at $L/w=2,\mathcal T=8$ do not. Those cells mean that the search did not supply a pair, not that the physical task is impossible.

Fifteen evaluated pairs have a crossing for $0<\sigma\le0.12$. At $\mathcal T=12,\beta=2$, independent refinement gives critical halfwidths approximately 0.900\%, 1.163\% and 1.813\% for $L/w=0.5,1,2$, respectively. The dependence is not a universal scaling law: for example, some other bandwidths have no crossing in the tested interval, and a different duration can alter that ordering.

\begin{figure}[ht]\centering\includegraphics[width=\linewidth]{main3_gaussian_regions.png}\caption{Gaussian fixed-policy selection regions. Rows and columns are sampled uncertainty and bandwidth values, not a continuously resolved phase diagram. Crosses mark directly computed crossings. Gray denotes a numerical tie using $\max(5\times10^{-7},0.005\min_i R_i)$; white denotes an unresolved policy search. Hatching marks cells where both mean errors exceed 0.01.}\label{fig:regions}\end{figure}

The criterion accurately predicts the small-error crossings for several geometries. At the reference $L/w=1,\mathcal T=12,\beta=2$, it gives about 1.1633\%, while refined propagation gives about 1.1631\%. Six boundaries, including a failure case, are independently checked with finer dynamics and higher quadrature order. The largest relative movement is approximately 0.17\%.

The approximation is not reliable everywhere. At $L/w=2,\mathcal T=16,\beta=4$, it predicts a halfwidth near 17.5\%, outside its empirical validity range, whereas the directly refined crossing is near 7.91\%. Figure~\ref{fig:criterion} and the full crossing table retain this failure. Large errors and Gaussian anharmonicity require the complete risk calculation; a formal positive ratio in Eq.~\eqref{eq:critical} is not sufficient.
\begin{figure}[ht]\centering\includegraphics[width=\linewidth]{main4_criterion.png}\caption{Left: a verified small-error risk crossing. Right: direct versus second-order thresholds across the library; the line is equality. Departures at larger error expose the finite domain of the approximation rather than being discarded.}\label{fig:criterion}\end{figure}

\subsection{Fixed-policy choice versus uncertainty-specific retuning}
The policy map addresses selection from a precomputed library. If the waveform is instead reoptimized for each $\sigma$, the optimization question changes. Since the nominal waveform is a feasible candidate in the same family, an exact risk minimum cannot exceed its risk. Retaining that feasible incumbent enforces the analogous inequality for the sampled training objective even under a finite search budget; independent validation is still required.

We retune at $\sigma=0.005,0.02,0.08$, starting from the nominal control with a cap of 300 dynamics sweeps. Nine-node validation gives retuned risks approximately $7.04\times10^{-6}$, $2.00\times10^{-5}$ and $5.48\times10^{-5}$. The corresponding frozen nominal risks are $1.32\times10^{-5}$, $2.11\times10^{-4}$ and $3.52\times10^{-3}$. Thus a crossing between the original frozen nominal and ensemble controls is not a universal boundary between what nominal and robust optimization can achieve. Retuning incurs a new, uncertainty-dependent computation, documented separately in the SM.

\subsection{Quantitative selection procedure}
For the stated library, first exclude commands that fail physical feasibility or points with no available policy pair. For a known depth-error distribution, use Eq.~\eqref{eq:critical} only when its sign conditions and validated small-error range apply. Otherwise compare directly integrated risks. Check the absolute performance target as well as the winner: a lower-risk choice can still be unacceptable. If the uncertainty model differs, or online retuning is allowed, reevaluate the policies rather than transferring the sampled boundary unchanged.

\section{Feasibility and performance bounds}
For a prescribed smooth target $q_d$, the known delay-free one-pole actuator is inverted by $q_{\rm cmd}=q_d+\dot q_d/b$. Writing $\lambda=1/b$, its position, speed and acceleration constraints are
\begin{equation}
 \ell_j\le q_d^{(j)}+\lambda q_d^{(j+1)}\le u_j,\qquad j=0,1,2.
 \label{eq:inversefeasibility}
\end{equation}
Their intersection gives an exact conditional feasibility interval for that specified construction. It is not the boundary of all transport strategies. For the degree-eleven auxiliary STA path, the computed threshold is about $\beta=1.765$ at $\mathcal T=8$ and $0.1719$ at $\mathcal T=12$.

Fixed command speed and acceleration with stationary endpoints imply
\begin{equation}
 T\ge\begin{cases}2\sqrt{L/A_{\max}},&L\le V_{\max}^2/A_{\max},\\
 L/V_{\max}+V_{\max}/A_{\max},&L>V_{\max}^2/A_{\max}.
 \end{cases}
\end{equation}
At $L=L_{\rm ref}$ this gives $\mathcal T\ge4.6$. It constrains the specified command task, not arbitrary quantum operations. A separate bounded-force probability argument in the SM gives a Gaussian fidelity-only necessary bound without inferring exact mean-state endpoints from fidelity. It is weaker here because it ignores most command/actuator restrictions and permits a much larger set of dynamics.

Feasible optimized controls give achieved upper limits, independently checked at fixed coefficients. For errors $10^{-2},10^{-3},10^{-4}$, the achieved duration values across the tested bandwidths are respectively about $7$--$7.5$, $9$ and $9$--$10$, leaving a substantial gap from 4.6. We therefore present implementable envelopes rather than a tight minimum-time theorem. A failed local search supplies no lower bound. The full pointwise convergence table, feasible-incumbent multi-start protocol and numerical tolerance qualifications are provided in the SM.
\begin{figure}[ht]\centering\includegraphics[width=\linewidth]{main5_feasibility.png}\caption{Achieved fidelity-time samples, necessary/achieved duration brackets and inverse feasibility for a specified STA path. Lines between sampled controls are visual guides, not certified continuous optimal frontiers.}\label{fig:bounds}\end{figure}
'''

SUPP=r'''\documentclass[10pt,a4paper]{article}
\usepackage[margin=22mm]{geometry}
\usepackage{amsmath,amssymb,graphicx,booktabs,longtable,hyperref}
\graphicspath{{../results/figures/}}
\renewcommand{\thefigure}{S\arabic{figure}}
\renewcommand{\thetable}{S\arabic{table}}
\title{Supplementary Material: Uncertainty-Induced Control Strategy Crossovers in Actuator-Constrained Optical-Tweezer Transport}
\author{}\date{}
\begin{document}\maketitle
\section{Physical units, preparation and metrics}
The numerical units are $a_0=\sqrt{\hbar/(m\omega_0)}=43.96$ nm, $\omega_0^{-1}=5.201\,\mu$s and energy $\hbar\omega_0$. For reference $U_0/h=1.94$ MHz and assumed $w=0.7\,\mu$m, $D=U_0/(\hbar\omega_0)=63.40$ and $W=w/a_0=15.924$, with $W^2=4D$. The reference distance is $L_{\rm ref}=w$. The fixed physical command limits correspond approximately to $0.0449$ m/s and $5.39\times10^3$ m/s$^2$.

The depth error $\delta$ multiplies $D$ in the Hamiltonian. In the primary model, the initial state is the actual-depth ground eigenstate and the final target is its translation to $L$. This represents shot-static calibration error present during preparation and transport. A distinct diagnostic starts from the nominal ground state and switches to the erroneous depth at transport onset; its target is the actual-depth final ground state. This is a preparation quench, not the same error convention. At uniform halfwidth 0.02 the nominal/ensemble mean errors change from about $2.113\times10^{-4}/7.885\times10^{-5}$ to $2.161\times10^{-4}/8.213\times10^{-5}$ under that alternative.

For the conditional thermal ensemble, $p_n\propto\exp[-(E_n-E_0)/(k_BT_a)]$ is normalized over the numerical negative-energy states. This is not canonical equilibrium including the free-space continuum. The same-state statistic is $\sum_np_n|\langle\phi_{n,L}|\mathcal U|\phi_{n,0}\rangle|^2$. Bound population projects onto all final negative-energy states. Squared Uhlmann fidelity instead equals $\|\sqrt{p}\,\Phi_L^\dagger\Psi_T\sqrt{p}\|_*^2$ for the corresponding orthonormal low-rank factors. These metrics are not interchanged.

\section{Actuator realization and independent sensitivity}
The primary response is $\dot Q=\beta(u-Q)$ in dimensionless time. For a held word on a subinterval of length $h$, the exact endpoint update is $Q_{j+1}=u_j+(Q_j-u_j)e^{-\beta h}$; the midpoint is evaluated analytically. Delay, digital hold and quantization precede this response. Smooth command derivatives are constrained before word generation; zero-order-hold word jumps are not interpreted as instantaneous analog velocities.

Independent scans multiply the physical depth or waist by 0.8 or 1.2 while retaining the original physical time, distance, command coefficients and actuator bandwidth. Bandwidth is separately changed to $\beta=0.5,1,2,4$. Thus these are fixed-control mismatch tests, not hidden renormalizations or reoptimized strategies. Digital tests use $\omega_0\Delta t_s=0,0.02,0.1,0.5$ and $\Delta q/w=0,0.001,0.01$, including coupled hold and quantization. No values are presented as instrument measurements.

\section{Solver, discrete adjoint and analytic reference}
Grid states absorb $\sqrt{\Delta x}$ and use Euclidean normalization. The Fourier kinetic wavevectors are $2\pi\,\mathrm{fftfreq}(N_x,\Delta x)$. At each time midpoint the Strang step is
\begin{equation}
 S_j=P_jKP_j,\quad P_j=e^{-iV_j\Delta\tau/2},\quad
 K=\mathcal F^{-1}e^{-ik^2\Delta\tau/2}\mathcal F.
\end{equation}
For $J=1-|\langle\phi|\psi_M\rangle|^2$, the terminal adjoint is $\lambda_M=\langle\phi|\psi_M\rangle\phi$. The discrete derivative includes both potential half steps and propagates the adjoint with their conjugates and $K^\dagger$. The center derivative is $\partial_QV=-4D(x-Q)e^{-2(x-Q)^2/W^2}/W^2$. Multiplying the time-resolved derivative by the filtered basis matrix gives command-coefficient gradients. Directional finite differences verify this chain; a separate test confirms batched evolution against scalar propagation.

For a harmonic trap with substep-constant centers,
\begin{equation}
 z=2\sin(\omega h/2)\sum_{j=0}^{M-1}q_j e^{i\omega(M-j-1/2)h},\quad
 x_c=\operatorname{Im}z,\quad v_c=\omega\operatorname{Re}z,
\end{equation}
and $n_{\rm ex}=[\omega(x_c-L)^2+v_c^2/\omega]/2$, $F_0=e^{-n_{\rm ex}}$. This independent response includes endpoint lag. An adaptive DOP853 time integrator supplies a further Gaussian reference, separate from adjoint verification.

\section{Parameter families, training and resource accounting}
The six polynomial basis functions are $64s^3(1-s)^3(2s-1)^k$, $k=0,\ldots,5$. The Sinc block uses six seeded random frequencies in $[1,6]$ and centers in $[0.1,0.9]$, multiplied by the same endpoint envelope. It is one randomized block, not full repeated dCRAB superiterations. The 17-variable adaptation uses ten auxiliary sine-envelope modes plus seven residual center modes; derivatives enter the inverse harmonic construction. A degree-nine stationary-endpoint base and additional endpoint constraints align the physical task with the other families. All common-setting families use the same wide coefficient safeguard $[-0.5,0.5]$, rather than disadvantaging the 17-variable family by retaining its source paper's smaller coefficient box.

The combined-error training scenarios are $(U/U_0,b/b_0,t_d\omega_0)=(1,1,0),(0.9,0.8,0.12),(1.1,1.2,0)$ with equal weights. Nominal training uses only the first. The primary maps freeze the resulting pair at each physical task before changing the depth-only evaluation distribution.

For resource matching, a forward or adjoint propagation on the common $768$-point, $900$-step optimization grid is one sweep. Objective evaluations consume two sweeps nominally or six for the three-scenario ensemble. Caps are enforced before an evaluation can exceed its allowance. Five starts are zero, constrained harmonic warm start and three seeded feasible perturbations. Allowed totals are five times 60, 120 or 240; early termination can leave unused allowance. Both used and allowed totals are archived. Classical setup, basis construction and stationary eigenstates are outside this sweep proxy, so equal sweeps are not asserted to be equal wall-clock cost.

The 64 new paired scenarios use seed 20261102, independent depth error uniform in $[-0.1,0.1]$, bandwidth multiplier in $[0.8,1.2]$ and delay in $[0,0.12]$. They are not used to choose coefficients or restart winners. At a lower cap, the feasible trace incumbent with lowest training loss is selected before testing. Maximum-budget five-start distributions retain budget exhaustion and performance failures separately.
\input{revision_tables/starts.tex}

\section{Mean and tail-risk statistics}
The reported $q_{.95}$ is the linearly interpolated sample quantile. Empirical CVaR$_{.95}$ integrates exactly the highest 5\% probability mass of the equally weighted empirical distribution. With 64 draws it uses the largest three errors plus 0.2 times the fourth, divided by 3.2. It is not the unweighted mean of the top four. The maximum sample is not a worst-case guarantee. Bootstrap intervals use 2000 within-scenario resamples; tail intervals remain uncertain because few observations occupy the tail. Optimization-start best/median statistics describe five starts only, not all possible local optima.
\input{revision_tables/tails.tex}

\section{Risk expansion, parameter regions and retuning}
For $r_i\in C^4$, Taylor expansion and symmetry under $\delta\sim\mathcal U[-\sigma,\sigma]$ give
\begin{equation}
 R_i=r_i(0)+\sigma^2r_i''(0)/6+\rho_i,\qquad |\rho_i|\le M_i\sigma^4/120
\end{equation}
if $|r_i^{(4)}|\le M_i$ throughout the interval. Hence $R_N-R_R=-\Delta_0+\sigma^2\Delta_2/6+\rho_N-\rho_R$. A sign prediction would be rigorous if the leading difference exceeded $(M_N+M_R)\sigma^4/120$ plus a certified numerical error. This study estimates fourth derivatives locally but does not enclose global $M_i$. It therefore reports a numerical validity test rather than a rigorous remainder certificate.

Second derivatives use centered steps 0.002 and 0.004. Fourth derivatives use
\begin{equation}
 r^{(4)}(0)\simeq\frac{r(2h)-4r(h)+6r(0)-4r(-h)+r(-2h)}{h^4},\quad h=0.004,0.008.
\end{equation}
Primary risk quadrature uses seven Gauss--Legendre nodes. Direct roots are bracketed using the sampled halfwidths $0,0.005,0.01,0.02,0.04,0.08,0.12$ and refined by fresh Gaussian propagation. Region colors compare actual integrated risks, with a tie threshold $\max(5\times10^{-7},0.005\min_iR_i)$. Four unsuccessful library searches remain unresolved. Hatching marks when neither available strategy reaches mean error 0.01.

The empirical quadratic-valid range requires each control's quadratic risk to agree with direct risk to $\max(10^{-7},0.1R_i)$. Six roots are independently recomputed at $N_x=1024,M=2400$, with 11-node root quadrature and 7/15-node residual checks. Their relative shifts are below 0.2\%; the high-noise failure of the prediction is preserved. The reference root additionally has the earlier $1536$-point, $4800$-step check. These root checks must not be replaced by a global maximum error from unrelated trajectories.
\input{revision_tables/crossings.tex}

For uncertainty-specific retuning, a three-node depth-only quadrature objective is minimized at $\sigma=0.005,0.02,0.08$, starting from the frozen nominal waveform with a 300-sweep cap. The feasible incumbent is retained. Independent nine-node evaluation compares nominal, frozen ensemble and retuned controls. Because the nominal waveform belongs to the same feasible family, a true minimum cannot have greater risk; this is a different question from selecting between two precomputed controls. It does not establish a globally optimal retuned frontier.
\begin{figure}[ht]\centering\includegraphics[width=\linewidth]{supp_retuning_starts.png}\caption{Uncertainty-specific retuning and five-start distributions. This comparison is distinct from the fixed-policy region map.}\end{figure}

\section{Pointwise grid, time and domain convergence}
Each waveform is held fixed during refinement. The table separately varies spatial grid at fixed time resolution, time steps at fixed spatial grid, and domain at fixed refined resolution. Position grids are periodic Fourier boxes; no absorber is used in the reported core results. The target overlap, its error change and the scientific performance difference are compared directly. Normalization alone is insufficient. For example, the $\mathcal T=12,\beta=2$ error and its approximately $4.14\times10^{-11}$ temporal change are both retained, while a different task may change by order $10^{-7}$.
\input{revision_tables/convergence.tex}

\section{Thermal and near-threshold convergence}
The thermal check uses three boxes/resolutions: $(N_x,M,m)=(1024,2400,32),(1536,2400,48),(2048,4800,64)$. All three produce 101 negative-energy states in this discretization. Every such input state is propagated before applying temperature weights. At $10\,\mu$K, enlarging/refining the calculation changes the nominal and ensemble same-state probabilities by approximately $3.7\times10^{-6}$ and $3.1\times10^{-6}$. The initial weight with $E>-0.5\hbar\omega_0$ is approximately $6.52\times10^{-5}$, explicitly identifying the weakly bound part of the ensemble. These checks establish numerical stability over the stated boxes, not a measured lifetime or complete continuum-limit survival theorem.
\input{revision_tables/thermal.tex}
\begin{figure}[ht]\centering\includegraphics[width=\linewidth]{supp_thermal_convergence.png}\caption{Conditional thermal metrics across the three spatial domains. The tables resolve differences not visible at this plotting scale.}\end{figure}

\section{Conditional feasibility and necessary bounds}
\subsection{Inverse actuator}
For $\dot q_{\rm act}=b(q_{\rm cmd}-q_{\rm act})$, the choice $q_{\rm cmd}=q_d+\dot q_d/b$ gives tracking error $\dot e=-be$ and $e(0)=0$. Thus tracking is exact for a known, continuous, delay-free response. Let $\lambda=1/b$. Each inequality $\ell_j\le q_d^{(j)}+\lambda q_d^{(j+1)}\le u_j$ supplies an interval or half-line in $\lambda$; intersecting them over time and $j=0,1,2$ is necessary and sufficient for this prescribed inverse command. Polynomial extrema reduce the mathematical condition to endpoints and derivative roots. Numerical root tolerances and conservative polynomial guards are retained; directed-rounding interval certification is not claimed.

The auxiliary degree-eleven smoothstep is $462s^6-1980s^7+3465s^8-3080s^9+1386s^{10}-252s^{11}$. Its first five endpoint derivatives vanish. With $q_d=q_c+\ddot q_c/\omega_0^2$, the inverse command has the shared stationary position/speed/acceleration endpoints. This conditional construction is not generalized to all possible controls.

\subsection{Command time bound}
For stationary command endpoints and fixed limits $V,A$, integrating the maximum speed envelope $\min(At,A(T-t),V)$ gives $T\ge2\sqrt{L/A}$ for $L\le V^2/A$, otherwise $T\ge L/V+V/A$. At $L=L_{\rm ref}$ this is $\mathcal T\ge4.6$. The bound concerns command endpoints, not arbitrary quantum operations. Local optimization failure gives no additional lower bound.

\subsection{Gaussian fidelity-only bound}
Suppose $|F(x,t)|\le F_{\max}$ and $X_0=\|x\psi_0\|$, $P_0=\|p\psi_0\|$ are finite. In the Heisenberg picture,
\begin{equation}
 x_H(T)=x+\frac{T}{m}p+\frac1m\int_0^T(T-s)F_H(s)\,ds,
\end{equation}
so $\|x\psi_T\|\le X_0+TP_0/m+F_{\max}T^2/(2m)$. For a pure target centered at $L$, let $p_{\rm tar}(R)$ be its probability in $[L-R,L+R]$, $0<R<L$. Fidelity $F_0\ge1-\epsilon$ implies $p_{\rm act}(R)\ge p_{\rm tar}(R)-\sqrt\epsilon$ by the trace-distance measurement bound. Therefore
\begin{equation}
 X_0+\frac{P_0}{m}T+\frac{F_{\max}}{2m}T^2
 \ge (L-R)\sqrt{\max(0,p_{\rm tar}(R)-\sqrt\epsilon)}.
\end{equation}
Solve the quadratic and maximize over chosen $R$ to obtain a conservative necessary time. The Gaussian maximum force is $2U_0e^{-1/2}/w$, obtained at $|x-q|=w/2$. With variable depth a uniform upper depth bound is needed. No final mean position or velocity is inferred from fidelity. Stationary moments/window probabilities are numerically evaluated; the bound is loose because it drops most command restrictions.

\subsection{Harmonic-only support relaxation}
For a harmonic oscillator driven by a one-pole actuator, its final center/velocity is $\int K(T-t)q_{\rm cmd}(t)dt$. At reference frequency one,
\begin{align}
 K_x(r)&=\frac{b}{b^2+1}[e^{-br}-\cos r+b\sin r],\\
 K_v(r)&=\frac{b}{b^2+1}[-be^{-br}+\sin r+b\cos r].
\end{align}
Pointwise command envelopes follow from fixed amplitude, speed, acceleration and stationary endpoints. Dropping temporal correlations enlarges the reachable set; its support is bounded by $\int\max(q_{\rm lo}n\cdot K,q_{\rm hi}n\cdot K)dt$. Positive separation from $(L,0)$ lower-bounds harmonic residual distance, giving infidelity at least $1-e^{-d^2/2}$. The numerical support includes a Lipschitz midpoint-error allowance. This is a harmonic-only relaxation and is never transferred to Gaussian fidelity.

\section{Public-source comparison audit and historical diagnostics}
The public 2024 data archive (DOI 10.5281/zenodo.12526758) has verified MD5 a31c7f926305411562f85e32b32e4ac0. We repropagate archived waveforms at the documented Sr parameters and compare interpolation/held-word conventions and two mass approximations. Differences from the archived optimizer metric remain unresolved. The linked code repository redirects to login; no optimized source coefficients or missing code are reconstructed from plots. This audit is a transparency record and is not used as evidence that our algorithm outperforms that work.

The 2026 public STA reference is repropagated at its published Rb parameters. The coarsest fast-case momentum grid aliases and is rejected; the expanded grid stabilizes the reference. Author optimized coefficients are unavailable in the inspected material. A source-equation parameter-family adaptation and a reference-waveform reproduction are different levels of comparison.
\begin{figure}[ht]\centering\includegraphics[width=\linewidth]{fig11.png}\caption{External-data audit, moved from the main text. Unresolved replay differences do not support a superiority claim.}\end{figure}

The following figures preserve the earlier pilot and preliminary diagnostics. They use their original stated assumptions and are not substituted for the new fixed-hardware Gaussian region map or equal-sweep comparisons.
\begin{figure}[ht]\centering\includegraphics[width=.9\linewidth]{fig2.png}\caption{Historical pilot commands with duration-scaled limits.}\end{figure}
\begin{figure}[ht]\centering\includegraphics[width=.9\linewidth]{fig3.png}\caption{Historical harmonic-surrogate versus Gaussian evaluation.}\end{figure}
\begin{figure}[ht]\centering\includegraphics[width=.9\linewidth]{fig4.png}\caption{Historical harmonic-only diagnostic winners; not the Gaussian regions in the main text.}\end{figure}
\begin{figure}[ht]\centering\includegraphics[width=.9\linewidth]{fig5.png}\caption{Historical achieved samples and a mean-trajectory force bound with its separate assumptions.}\end{figure}
\begin{figure}[ht]\centering\includegraphics[width=.9\linewidth]{fig6.png}\caption{Historical 128-scenario pilot and thermal truncation check, distinct from the new 64-scenario resource-matched study.}\end{figure}
\begin{figure}[ht]\centering\includegraphics[width=.9\linewidth]{fig9.png}\caption{Earlier same-iteration family comparison, retained for provenance; equal dynamics-sweep budgets supersede it in the main comparison.}\end{figure}

\section{Reproduction and remaining scope}
Run \texttt{experiments/reproduce\_major\_revision.py} for the current study. It preserves the frozen inputs and records budgets, seeds, rejected candidates and diagnostics. The earlier extension and pilot entry points remain separate. Model assumptions, preparation convention, parameter provenance and statistical definitions above are sufficient to interpret the tables without relying on JSON field names. The machine-readable files additionally provide full waveforms and trace inputs for verification.

The crossovers, region maps, resource-matched comparisons and thermal-box checks reported here are completed calculations. Measured transfer functions, fully correlated/time-dependent noise, complete three-dimensional dynamics, internal-state coherence and exact global optimality remain outside scope. The unresolved external author-code replay is explicitly retained as an access/reproduction limitation rather than a claim about the source paper.
\end{document}
'''

(paper/'manuscript.tex').write_text(MAIN.replace('__BIB__',bib),encoding='utf-8')
(paper/'boundary_results.tex').write_text(BOUNDARY,encoding='utf-8')
(paper/'supplement.tex').write_text(SUPP,encoding='utf-8')
print('Existing manuscript.tex, boundary_results.tex and supplement.tex revised in place.')
