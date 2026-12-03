"""Apply the second-review editorial layer to existing saved TeX sources, idempotently."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1];paper=ROOT/'paper'
def block(text,name,content,anchor):
    begin='% ROUND2 '+name+' BEGIN';end='% ROUND2 '+name+' END'
    text=re.sub(re.escape(begin)+r'.*?'+re.escape(end)+r'\n*', '',text,flags=re.S)
    assert anchor in text,anchor
    return text.replace(anchor,begin+'\n'+content+'\n'+end+'\n'+anchor,1)

p=paper/'manuscript.tex';s=p.read_text(encoding='utf-8').replace('[!htbp]', '[ht]')
abstract=r'''Reliable optical-tweezer transport requires a choice between nominal accuracy and tolerance to actuator and trap uncertainty. We formulate this choice as a competition between the nominal excitation penalty $\Delta_0$ of a fixed ensemble-trained waveform and its depth-error curvature gain $\Delta_2$. The conditional threshold $\sigma_c^2=6\Delta_0/\Delta_2$ is useful only when the sign of the predicted risk difference survives the estimated higher-order correction. Full finite-depth Gaussian dynamics under fixed command constraints yields 15 crossovers among 32 executable policy pairs spanning distance, duration and bandwidth. The shortest-duration pairs all lack a curvature gain, while at a common longer duration the nominal penalty grows faster with distance than the gain, shifting the crossover from approximately 0.90\% to 1.16\% and 1.81\%. Direct evaluation identifies large-error failures of the quadratic rule. Equal propagation budgets, five starts and paired held-out confidence intervals distinguish supported mean-risk reductions from unresolved rankings and uncertain tail effects. Kinematic necessary bounds, specified inverse-actuator feasibility and numerically achieved time upper bounds complete the design picture without implying global optimality. The result is an interpretable, model-specific selection procedure with explicit approximation, statistical and physical limits.'''
s=re.sub(r'\\begin\{abstract\}.*?\\end\{abstract\}',lambda m:'\\begin{abstract}\n'+abstract+'\n\\end{abstract}',s,flags=re.S)
s=s.replace('Quantity & Reference value / scan & Classification','Quantity & Reference value / scan & Reference or assumption')
s=re.sub(r'^Command limits &.*?\n|^One-pole response &.*?\n','',s,flags=re.M)
s=re.sub(r'^Thermal temperature &.*?\n',lambda m:'Thermal temperature & $0.2,2,10\\,\\mu$K & Assumed conditional-state diagnostic\\\\\nCommand limits & Eq.~\\eqref{eq:constraints} & Design assumptions\\\\\nOne-pole response & Eq.~\\eqref{eq:actuator} & Uncalibrated model assumption\\\\\n',s,flags=re.M)
start='The equal-budget ';end='\\begin{figure}[ht]\\centering\\includegraphics[width=\\linewidth]{main2_budget.png}'
a=s.index(start,s.index('Restarts are selected'));b=s.index(end,a)
s=s[:a]+r'''The equal-budget curves in Fig.~\ref{fig:budget} are descriptive; Table~\ref{tab:paired} gives paired differences at the largest allowance. Negative differences favor the first named strategy. The intervals resample the same 64 scenario indices for both fixed controls, with 20,000 bootstrap replicates. They are pointwise 95\% percentile intervals conditional on the selected controls, not simultaneous guarantees over families or uncertainty in rerunning optimization. An interval containing zero is classified as unresolved.

At $\mathcal T=8$, polynomial and Sinc ensemble-minus-nominal mean intervals include zero. Only the 17-variable adaptation has a supported mean reduction within its family; all three within-family CVaR differences remain unresolved. At $\mathcal T=12$, all three within-family mean and CVaR reductions have intervals below zero. The Sinc-minus-polynomial ensemble mean difference is approximately $-1.74\times10^{-4}$ with interval $[-2.39,-1.12]\times10^{-4}$. This is a conditional comparison, not a claim of universal family superiority. Robust training is not optimal under all parameter conditions.

The observed short-time polynomial mean change, $-0.00178$, accompanies an increased maximum sampled error (0.212 to 0.232) and an observed CVaR change of $+0.00360$. Both its mean and CVaR difference intervals contain zero, so this is a descriptive counterexample to guaranteed tail improvement, not evidence of a statistically established tail deterioration. A mean-risk objective alone does not protect unfavorable shots. With 64 samples, empirical CVaR$_{.95}$ contains only 3.2 observations of tail mass; its intervals quantify sampling instability but cannot characterize unseen rare failures.

\begin{table}[ht]\centering\scriptsize
\caption{Paired differences [pointwise 95\% bootstrap interval], largest equal allowance (1200 sweeps). R--N denotes ensemble minus nominal in the same family; the other rows compare ensemble families. Intervals containing zero indicate unresolved advantage. No multiplicity correction is applied.}\label{tab:paired}
\begin{tabular}{llrr}\toprule
$\mathcal T$ & First minus second & Mean difference [95\% CI] & CVaR$_{.95}$ difference [95\% CI]\\\midrule
\input{revision_tables/paired_main.tex}
\end{tabular}\end{table}

'''+s[b:]
discussion=r'''The primary selection problem has four stages: establish hardware feasibility, compare the nominal excitation cost with the uncertainty-curvature gain, test the resulting preference against complete Gaussian risks and paired uncertainty intervals, and check the achieved absolute error against the required target. Neither a crossover nor a statistically supported relative improvement alone establishes acceptable transport.

The curvature trends in Fig.~\ref{fig:criterion} concern waveforms trained against combined depth, bandwidth and delay errors. A negative $\Delta_2$ is therefore physically admissible: suppressing one actuator-error combination need not flatten the depth-only response. The observed time and bandwidth trends are properties of this trained library, not monotonicity theorems for all controls.

The one-pole model captures lag and smoothing but does not represent all AOD acoustic transit effects, resonances, frequency-dependent diffraction efficiency, galvanometer mechanical modes or cross-axis coupling. Its bandwidth and delay are scenario assumptions, not a fit to the cited apparatus. A calibrated transfer function could change both policy feasibility and the crossover. Static depth uncertainty describes shot-to-shot calibration drift slow compared with a transport; it omits time-dependent heating and correlations. The one-dimensional approximation applies when transverse motion and coupling can be neglected, rather than to arbitrary fast three-dimensional trajectories.

The thermal calculations condition the initial distribution on the modeled bound spectrum and assume an initial incoherent equilibrium mixture. They do not determine an experimental loading distribution, rethermalization, collision losses or lifetime. Ground-state overlap counts excited bound atoms as errors; bound-subspace population counts a different event. Neither is automatically an atom-survival probability in an open device, and neither is an internal-qubit or gate fidelity.

The waist counterexample is particularly restrictive. At fixed physical time and distance, $w\mapsto0.8w$ changes local curvature and the finite-depth spectrum together; $\omega\propto1/w$ at fixed depth, and the physical excursion in waist units increases. The ensemble was not trained against this variation: its error rises to about 0.118 while the nominal waveform gives 0.00181. This sensitivity scan demonstrates lack of transfer to a different waist; it does not isolate a unique causal mechanism without additional diagnostics. Digital sampling and quantization likewise require evaluation of the realized command.

The three boundary constructions answer distinct design questions. The command-time lower bound rejects impossible command schedules under the stated endpoints, the specified STA inverse test checks one analytic construction at a given bandwidth, and a feasible simulated control supplies an achieved upper bound on the modeled minimum time at its target. Their gap remains because the lower bound discards quantum excitation and most actuator restrictions, while local finite-basis optimization is only a restricted constructive search. These bounds guide screening and resource allocation, not a claim of a tight quantum speed limit.

The scientific outcome is thus a sign- and validity-aware rule for selecting among executable policies. Higher-order risk changes, statistically unresolved comparisons and model mismatch are explicit reasons to use direct evaluation or retuning. The data support conditional strategy changes, rather than universal robustness or a globally optimal transport frontier.'''
a=s.index('\\section{Discussion and conclusion}')+len('\\section{Discussion and conclusion}');b=s.index('\\section*{Data and code availability}',a)
# Keep the physical-scope figure while consolidating scattered discussion paragraphs.
fig=re.search(r'\\begin\{figure\}.*?main6_physical_scope.*?\\end\{figure\}',s[a:b],re.S).group(0)
s=s[:a]+'\n'+discussion+'\n\n'+fig+'\n\n'+s[b:]
p.write_text(s,encoding='utf-8')

p=paper/'boundary_results.tex';s=p.read_text(encoding='utf-8').replace('[!htbp]', '[ht]')
interpret=r'''A useful physical decomposition follows by writing $e_i(\delta)=Q_L(\delta)\psi_i(T;\delta)$, where $Q_L=I-|\phi_{0,L}(\delta)\rangle\langle\phi_{0,L}(\delta)|$. Since $r_i=\|e_i\|^2$,
\begin{equation}
 r_i''(0)=2\|e_i'(0)\|^2+2\operatorname{Re}\langle e_i(0),e_i''(0)\rangle.
 \label{eq:curvaturephysics}
\end{equation}
The first term is the squared sensitivity of the excited component; the second is interference with the residual nominal excitation. Derivatives include the depth dependence of preparation and of the target projector. Thus curvature is not necessarily positive, and a control with lower nominal excitation need not have lower curvature. Near the harmonic limit a static depth error shifts the oscillation frequency as $\omega(\delta)\simeq\omega_0\sqrt{1+\delta}$ and changes phase cancellation along the filtered trajectory. Finite Gaussian depth and command constraints alter both terms. This explains why nominal accuracy and uncertainty sensitivity must be measured separately; it does not attribute every observed trend to anharmonicity alone.

Define the predicted difference $D_2=\Delta_0-\sigma^2\Delta_2/6$ and $E_4=(M_N+M_R)\sigma^4/120$. If actual derivative bounds are available, $D_2>E_4$ guarantees nominal lower risk and $D_2<-E_4$ guarantees ensemble lower risk. Inside $|D_2|\le E_4$ the expansion does not resolve the preference. For the present numerical library we replace this rigorous enclosure by the directly measured sum of the two quadratic residuals plus the numerical tie tolerance. A dot in Fig.~\ref{fig:regions} requires this margin test and the individual-risk validity test at that sampled point. It is an empirical sign check, not a derivative-bound certificate or an interpolation guarantee. Near a crossing the margin vanishes, so direct root evaluation is essential even when individual-risk approximations are accurate.'''
s=block(s,'PHYSICS',interpret,'\\subsection{Gaussian policy regions across time, bandwidth and distance}')
trends=r'''The full coefficient table (SM) makes the region map interpretable. All 32 evaluated pairs have $\Delta_0>0$: the ensemble waveform spends some nominal accuracy to accommodate the training errors. Fourteen pairs have $\Delta_2<0$ and hence no small-error compensation mechanism; eighteen have $\Delta_2>0$, of which fifteen cross within the sampled interval. Positive gain alone therefore does not establish a reachable crossover.

Duration changes this balance. All eight feasible pairs at $\mathcal T=8$ have negative $\Delta_2$; the combined-error training does not improve depth-only curvature there. At $\mathcal T=12$, all six pairs with $\beta=2$ or 4 have positive gain and a crossing. The weak-bandwidth pairs at the two shorter distances instead retain negative gain. At $\mathcal T=16$, both shorter-distance libraries have positive gain at every bandwidth, although two reference-distance pairs still have no crossing within 12\%. These are empirical library trends; increasing time is not a monotonic guarantee across geometries.

At fixed $\mathcal T=12,\beta=2$, increasing $L/w$ from 0.5 to 1 to 2 gives $\Delta_0\simeq(9.69\times10^{-6},6.76\times10^{-5},7.04\times10^{-4})$ and $\Delta_2\simeq(0.717,3.00,12.9)$. Across the fourfold distance increase, the gain grows about 18-fold, but the nominal penalty about 73-fold. Their ratio, rather than either coefficient alone, drives the rising threshold in Fig.~\ref{fig:criterion}(c). Conversely, increasing bandwidth from 2 to 4 at $\mathcal T=12$ raises the nominal penalty by factors of approximately 9.2, 5.9 and 3.4 across the three distances, while the gain rises only about 1.3-fold. The crossover therefore moves upward even though the actuator is faster. Reoptimization and interference prevent a universal bandwidth ordering.'''
s=block(s,'TRENDS',trends,'\\begin{figure}[ht]\\centering\\includegraphics[width=\\linewidth]{main3_gaussian_regions.png}')
dot_sentence='Dots identify sampled preferences resolved by the quadratic sign-margin check and individual-risk validity test; undotted colors rely on direct Gaussian risks.'
s=re.sub(r'\s*'+re.escape(dot_sentence),'',s)
s=s.replace('Hatching marks cells where both mean errors exceed 0.01.','Hatching marks cells where both mean errors exceed 0.01. '+dot_sentence,1)
validity=r'''We define the sampled validity prefix as the largest consecutively passing halfwidth starting at zero; it does not certify the intervals between nodes. Thirteen of the fifteen formal quadratic thresholds lie within that prefix. For the remaining two ($L/w=2,\mathcal T=16$, $\beta=1,4$), the quadratic predictions lie outside prefixes of 4\% and 1\%, respectively; direct risks are required. The latter has a particularly small gain, $\Delta_2\simeq0.0103$, so the quadratic difference is shallow and higher-order corrections can dominate before its formal root. The individual-risk tolerance also need not ensure an accurate root: the $L/w=2,\mathcal T=12,\beta=0.5$ case passes the sampled risk test to 12\%, yet its predicted root is approximately 8.81\% versus a direct 9.36\%. Root sensitivity and cancellation of two risks must be checked separately. We attribute failure to the measured higher-order remainder and small difference slope; separating its anharmonic, spectral and control-interference components would require additional diagnostics.'''
s=block(s,'VALIDITY',validity,'\\subsection{Fixed-policy choice versus uncertainty-specific retuning}')
s=s.replace('Left: a verified small-error risk crossing. Right: direct versus second-order thresholds across the library; the line is equality. Departures at larger error expose the finite domain of the approximation rather than being discarded.',r'(a) Nominal penalty versus curvature gain, colored by duration and shaped by distance. (b) Direct versus quadratic thresholds; filled symbols mean the prediction lies within the sampled validity prefix, open symbols mean it does not. Shapes match (a); the dashed line is equality. (c) Distance dependence of both coefficients relative to their reference-distance values. (d) Full Gaussian risks and quadratic predictions for the reference small-error crossing. Prefix membership alone does not certify a root.')
s=re.sub(r'\\section\{Feasibility and performance bounds\}.*?(?=For a prescribed smooth target)',lambda m:r'''\section{Feasibility and performance bounds}
Three different statements must be separated: a necessary kinematic bound for commands with specified endpoints; exact conditional feasibility of a specified inverse-compensated STA construction; and an achieved upper bound furnished by a feasible propagated control. Only the first can exclude all commands under its stated assumptions, and only the second certifies that particular construction. The third does not establish global optimality.

''',s,flags=re.S)
p.write_text(s,encoding='utf-8')

p=paper/'supplement.tex';s=p.read_text(encoding='utf-8').replace('[!htbp]', '[ht]')
paired=r'''\subsection{Paired differences and statistical scope (second review)}
For each fixed pair selected solely by training loss at the largest budget, we draw 20,000 independent bootstrap resamples of the 64 test indices using seed 2026110202. The same indices resample both controls; we compute the difference of the means, the difference of sample quantiles, the difference of maxima and the difference of empirical CVaRs in every replicate. The last three are differences of nonlinear statistics, not quantiles of per-shot differences. Percentile endpoints are the 2.5th and 97.5th percentiles. No explicit advantage is assigned when the interval includes zero.

These are pointwise, exploratory intervals conditional on optimized controls and on iid scenarios from the declared uniform test distribution. They neither integrate random optimization outcomes nor correct for the 18 pair comparisons or multiple endpoints. The five-start experiment addresses search variability separately. The empirical maximum is a finite-sample diagnostic, not an estimator of a certified population worst case. Tail estimates use only 3.2 observations of effective mass; bootstrap uncertainty cannot reveal failures absent from the test sample. We therefore report uncertainty rather than infer rare-event protection.

{\scriptsize
\begin{longtable}{lllrl}
\caption{All largest-budget paired differences with pointwise 95\% intervals. Negative values favor the first named control (A). ``Unresolved'' means the interval includes zero.}\\
\toprule $\mathcal T$ & A minus B & Metric & Difference [95\% CI] & Interpretation\\\midrule\endfirsthead
\toprule $\mathcal T$ & A minus B & Metric & Difference [95\% CI] & Interpretation\\\midrule\endhead
\input{revision_tables/paired_full.tex}
\end{longtable}}'''
s=block(s,'PAIRED',paired,'\\section{Risk expansion, parameter regions and retuning}')
curvature=r'''\subsection{Coefficient map and sign-margin diagnostics (second review)}
The table below reports every feasible pair, including no-crossing pairs, rather than only successful roots. The final column is the largest consecutive passing sampled halfwidth from zero under the individual-risk quadratic tolerance. It is not a continuous validity certificate. In the main region map a dot additionally requires $|\Delta_0-\sigma^2\Delta_2/6|$ to exceed the sum of the two measured absolute quadratic residuals plus the numerical tie threshold. This triangle-inequality check connects the approximation to the risk-ordering decision, while using direct Gaussian risks as its empirical reference. It does not provide an independent prediction outside the verified sample points.
\begin{longtable}{rrrrrr}
\caption{Nominal penalty, curvature gain and sampled validity prefix.}\\
\toprule $L/w$ & $\mathcal T$ & $\beta$ & $\Delta_0$ & $\Delta_2$ & Prefix (\%)\\\midrule\endfirsthead
\toprule $L/w$ & $\mathcal T$ & $\beta$ & $\Delta_0$ & $\Delta_2$ & Prefix (\%)\\\midrule\endhead
\input{revision_tables/curvature_full.tex}
\end{longtable}'''
s=block(s,'COEFFICIENTS',curvature,'\\section{Pointwise grid, time and domain convergence}')
p.write_text(s,encoding='utf-8')
print('Second-review text applied in place.')
