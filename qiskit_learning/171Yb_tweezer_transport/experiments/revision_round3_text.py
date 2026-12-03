"""Third-review manuscript layer; safe to repeat after the round-two layer."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1];paper=ROOT/'paper'
def block(text,name,content,anchor):
    begin='% ROUND3 '+name+' BEGIN';end='% ROUND3 '+name+' END'
    text=re.sub(re.escape(begin)+r'.*?'+re.escape(end)+r'\n*','',text,flags=re.S)
    assert anchor in text,anchor
    return text.replace(anchor,begin+'\n'+content+'\n'+end+'\n'+anchor,1)
p=paper/'manuscript.tex';s=p.read_text(encoding='utf-8')
abstract=r'''Hardware distortion makes the choice between nominal accuracy and robustness an operating-point dependent decision in optical-tweezer transport. We relate that decision to the nominal excitation penalty $\Delta_0$ of a fixed ensemble-trained waveform and its depth-error curvature gain $\Delta_2$. Their competition gives a conditional crossover $\sigma_c^2=6\Delta_0/\Delta_2$; a higher-order sign-margin check specifies when that prediction can resolve the preferred policy. Full one-dimensional finite-depth Gaussian dynamics yields 15 crossovers among 32 feasible policy pairs. The coefficient map explains why longer duration can enable a sensitivity gain and why faster actuation need not lower the crossover threshold. Three new parameter tasks test forecasts frozen before broad-uncertainty validation, with prediction errors and numerical refinement reported explicitly. Equal propagation budgets and exploratory paired mean-risk intervals provide supporting comparisons, with CVaR as a secondary diagnostic. The result is a physically interpreted selection rule for a finite executable policy library, with explicit limits from approximation error, statistics and model mismatch. Feasibility and time brackets support its use without establishing a globally optimal transport frontier.'''
s=re.sub(r'\\begin\{abstract\}.*?\\end\{abstract\}',lambda m:'\\begin{abstract}\n'+abstract+'\n\\end{abstract}',s,flags=re.S)
s=re.sub(r'Our contributions are .*?(?=\\section\{Physical model and constraints\})',lambda m:r'''The central contribution is a physically interpreted and validity-aware rule for choosing between executable transport policies. The Gaussian coefficient map explains the competing nominal cost and sensitivity gain, and prospective off-grid tasks test the rule beyond the original map. Resource-matched optimization and paired statistics support this decision; inverse-actuator feasibility and time brackets delimit the design space. The local one-dimensional model is motivated by ytterbium tweezer operation \cite{li}.

''',s,flags=re.S)
a=s.index('Restarts are selected using training loss only.');b=s.index('\\begin{figure}[ht]\\centering\\includegraphics[width=\\linewidth]{main2_budget.png}',a)
s=s[:a]+r'''Restarts are selected using training loss only. Evaluation uses 64 paired held-out depth, bandwidth and delay scenarios, independent of the pilot sample. The primary endpoint is the difference in mean motional infidelity; empirical CVaR$_{.95}$ is a secondary risk diagnostic. Quantiles, sample maxima, all cross-family comparisons and optimization-start diagnostics are reported in the SM.

The equal-budget curves in Fig.~\ref{fig:budget} are descriptive. Table~\ref{tab:paired} focuses on within-family ensemble-minus-nominal differences at the largest allowance. Negative differences favor ensemble training. We jointly resample the same 64 scenario indices for both fixed controls, with 20,000 replicates, and report pointwise 95\% percentile intervals. The full set of 18 pair comparisons is exploratory and unadjusted for multiplicity; these intervals do not constitute simultaneous confirmatory inference over families or account for rerunning optimization. Intervals containing zero indicate unresolved advantage.

At $\mathcal T=8$, polynomial and Sinc mean-difference intervals include zero, whereas the 17-variable adaptation has an interval below zero. At $\mathcal T=12$, all three within-family mean differences have intervals below zero. These are conditional, exploratory findings for the declared search and test protocol. Robust training is not optimal under all parameter conditions.

CVaR differences remain unresolved for all three within-family comparisons at $\mathcal T=8$ and have intervals below zero at $\mathcal T=12$. With 64 samples, empirical CVaR$_{.95}$ uses only 3.2 observations of tail mass; neither these intervals nor sample maxima reliably guarantee protection against rare failures. Complete tail statistics and the observed mean/tail trade-off are retained in the SM.

\begin{table}[ht]\centering\scriptsize
\caption{Exploratory ensemble-minus-nominal paired differences [pointwise 95\% interval], largest equal allowance (1200 sweeps). Mean infidelity is primary; CVaR$_{.95}$ is secondary. Zero-crossing intervals indicate unresolved advantage. The 18-comparison analysis is unadjusted for multiplicity; complete results are in the SM.}\label{tab:paired}
\begin{tabular}{llrr}\toprule
$\mathcal T$ & Family & Mean difference [95\% CI] & CVaR$_{.95}$ difference [95\% CI]\\\midrule
\input{revision_tables/paired_focused.tex}
\end{tabular}\end{table}

'''+s[b:]
conclusion=r'''The central result is a conditional policy-selection rule: executable nominal and ensemble waveforms exchange preference when sensitivity reduction compensates the nominal excitation cost. The original coefficient map explains this competition; the prospectively frozen off-grid tests assess its predictive use on new tasks. Selection requires sign and higher-order validity checks, followed by direct Gaussian evaluation when those checks fail. Equal-budget comparisons provide exploratory supporting evidence, rather than a universal ranking of robust control. Feasibility constructions and time brackets delimit the design task and do not add a claim of global optimality. Model mismatch and uncertain tail behavior remain explicit limits on transfer to an apparatus.'''
s=s.replace('The scientific outcome is thus a sign- and validity-aware rule for selecting among executable policies. Higher-order risk changes, statistically unresolved comparisons and model mismatch are explicit reasons to use direct evaluation or retuning. The data support conditional strategy changes, rather than universal robustness or a globally optimal transport frontier.',conclusion)
p.write_text(s,encoding='utf-8')

p=paper/'boundary_results.tex';s=p.read_text(encoding='utf-8')
holdout=r'''\subsection{Prospective validation at new parameter tasks}
We select three tasks absent from the original grid: $(L/w,\mathcal T,\beta)=(0.75,12,2)$, $(1.25,14,3)$ and $(0.75,8,1.5)$. Task selection precedes their optimization and broad-risk calculation. The first probes a new distance, the second a new distance, duration and bandwidth, and the third the short-duration regime without a predicted curvature gain. Two fixed polynomial policies per task are trained by the original nominal/combined-error protocol using two starts each; training loss selects the feasible controls.

For each pair we evaluate only the local offsets $\delta=0,\pm0.002,\pm0.004,\pm0.008$ to obtain $\Delta_0$ and two estimates of $\Delta_2$. All three forecasts are saved before evaluating broad uncertainty distributions. Positive-gain cases receive a prospective search bracket from the two quadratic roots enlarged by 10\%. This is a heuristic test bracket, not a confidence interval or a fourth-order certificate. The negative-gain case predicts no local nominal-to-ensemble transition and is tested through $\sigma=0.04$. It does not predict the entire large-error regime.

\begin{table}[ht]\centering\scriptsize
\caption{New-task forecasts and independent full-Gaussian validation. Thresholds and brackets are depth halfwidths in percent. Relative prediction error compares the $h=0.004$ quadratic root with the direct root; a dash denotes no root in the tested local interval. Brackets were frozen before validation.}\label{tab:holdout}
\begin{tabular}{lrrrr}\toprule
$(L/w,\mathcal T,\beta)$ & Prediction [bracket] & Direct root & Rel. error & Refined shift\\\midrule
\input{revision_tables/holdout_main.tex}
\end{tabular}\end{table}

Full Gaussian validation uses 11-node uniform-risk quadrature with $N_x=1024$ and 2400 time steps. Each located root is additionally checked at $N_x=1536$, 4800 steps and 15 quadrature nodes. Table~\ref{tab:holdout} reports all selected tasks, including a no-crossing forecast; the new roots appear as stars in Fig.~\ref{fig:criterion}. No validation outcome is used to retune the controls or the search bracket. The SM records local coefficients and actual validation risk differences.

Both new roots fall inside their prospective brackets. The relative prediction errors against refined roots are approximately 0.014\% and 0.417\%, while independent refinement shifts the roots by approximately 0.004\% and 0.009\%. The quadratic risk approximation passes the individual-risk tolerance at the tested halfwidths from zero through 4\% in all three tasks. The third retains nominal lower risk at all those nodes; this sampled result does not exclude an unresolved narrow transition between nodes. Agreement at these tasks supports local use of the criterion, subject to the same smoothness and higher-order checks as the original map.

This tests transfer of the local risk criterion to newly trained fixed policies. It requires their small-error responses and is not a predictor of a threshold from $(L/w,\mathcal T,\beta)$ alone. Three deliberately selected tasks provide limited prospective evidence, not a random generalization sample or a universal scaling law.'''
s=block(s,'HOLDOUT',holdout,'\\subsection{Fixed-policy choice versus uncertainty-specific retuning}')
s=s.replace('Prefix membership alone does not certify a root.','Prefix membership alone does not certify a root. Black stars in (a,b) denote the prospectively selected new tasks; the no-crossing task appears only in (a).') if 'Black stars in (a,b)' not in s else s
p.write_text(s,encoding='utf-8')

p=paper/'supplement.tex';s=p.read_text(encoding='utf-8')
details=r'''\subsection{Prospective new-task validation}
The three tasks, fixed controls, local-error data, two curvature estimates and heuristic prediction brackets are stored in \texttt{holdout\_predictions.json}. The prediction file is completely written before any broad-risk validation; its SHA256 is recorded in every validation record. This ordering prevents post-validation bracket adjustment within the recorded protocol, although it is a local archive record rather than independent public preregistration. Only the fixed policies are tested: the new tasks do not enter fitting of the original coefficient trends.

For positive $\Delta_0,\Delta_2$, let $s_{.002}$ and $s_{.004}$ be roots from the two local stencils. The prospective bracket is $[0.9\min s_h,1.1\max s_h]$. This arbitrary, declared 10\% envelope is a falsifiable forecast range rather than a proven error bar. No positive ratio exists for the negative-gain case; direct risks test its local preference up to 4\% only. The table reports the actual risk difference $R_R-R_N$: positive favors nominal, negative favors ensemble.

{\scriptsize\begin{longtable}{rrrrrrr}
\caption{Prospective task coefficients and full-Gaussian test risks. The original 32-pair map is unchanged.}\\
\toprule $L/w$ & $\mathcal T$ & $\beta$ & $\Delta_0$ & $\Delta_2$ & $\sigma$ (\%) & $R_R-R_N$\\\midrule\endfirsthead
\toprule $L/w$ & $\mathcal T$ & $\beta$ & $\Delta_0$ & $\Delta_2$ & $\sigma$ (\%) & $R_R-R_N$\\\midrule\endhead
\input{revision_tables/holdout_full.tex}
\end{longtable}}

The mean/tail counterexample remains descriptive: for short-time polynomial policies the observed mean difference is $-0.00178$ while CVaR changes by $+0.00360$ and the sampled maximum increases from approximately 0.212 to 0.232. Both paired mean and CVaR intervals contain zero; neither improvement nor deterioration is established as a population claim. All 18 pairs and four metrics are exploratory; no family-wide confirmatory conclusion is inferred from unadjusted endpoints.'''
s=block(s,'HOLDOUT',details,'\\section{Pointwise grid, time and domain convergence}')
p.write_text(s,encoding='utf-8')
print('Third-review editorial layer applied.')
