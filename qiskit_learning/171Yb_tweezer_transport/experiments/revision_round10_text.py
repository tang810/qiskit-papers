"""Operational selection table, source-specific provenance and concise positioning."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'paper/manuscript.tex';s=p.read_text(encoding='utf-8')
intro=r'''Movable optical tweezers support programmable neutral-atom geometries. Finite actuator response and trap uncertainty make the preferred transport waveform depend on the operating point. We study how to select an executable waveform from a fixed candidate library for a specified error distribution and fidelity target.

Shortcuts to adiabaticity (STA) combine inverse engineering and optimization to suppress final excitation \cite{sta_review,chen}. Harmonic transport admits frequency-domain cancellation robust to spring-constant errors \cite{guery}; transport-noise analysis \cite{lu_noise}, robust two-level STA \cite{ruschhaupt} and filter-function theory \cite{green} establish complementary sensitivity methods. Ensemble control \cite{li_ensemble,glaser}, hardware-aware optimization \cite{hincks,motzoi} and constrained searches \cite{riviello} provide waveform-design tools.

Finite-depth transport studies include enhanced STA \cite{whitty}, finite-temperature optimization \cite{pagano,zenodo}, moving/static-tweezer transfer \cite{cicali} and experimental STA along straight and curved paths \cite{hwang}. Wang et al.~\cite{wang} optimize trajectory and joint center--depth controls in a Gaussian well and evaluate paired noise scenarios. These works address waveform construction and transport performance. Our complementary question is which of two already constructed, actuator-feasible waveforms should be selected as uncertainty changes.

We connect the nominal excitation penalty $\Delta_0$ with the depth-error curvature gain $\Delta_2$, including preparation and target-state sensitivity, through the conditional uniform-halfwidth threshold $\sigma_c^2=6\Delta_0/\Delta_2$. A coefficient map identifies policy reversals across duration, distance and bandwidth; full Gaussian risks supply an a posteriori higher-order diagnostic. Three new-task forecasts are frozen before broad-risk evaluation, and equal propagation allowances compare the cost of constructing candidate controls. The resulting procedure takes a feasible fixed pair, its local responses, an uncertainty model and an absolute error target as inputs, and returns a validated policy choice or a request for direct risk evaluation. Its scope is the tested small-error response of that library. The local ytterbium setting is motivated by Li et al.~\cite{li}.'''
a=s.index(r'\section{Introduction}')+len(r'\section{Introduction}');b=s.index(r'\section{Physical model and constraints}',a)
s=s[:a]+'\n'+intro+'\n\n'+s[b:]
s=s.replace(r'Literature loading setting \cite{li}',r'Published Fig.~2 \cite{li}')
old='The Li et al. parameter values and apparatus descriptions used here are taken from the author preprint arXiv:2506.15633v1, including its appendices. They have not been cross-checked against the final published supplementary material and may differ from that version.'
new=r'''The loading depth $U_0/h=1.94$ MHz is reported in Fig.~2 of the published Science article \cite{li}. It is a literature loading condition, not a measured transport operating point for this study. The crossed-AOD array generation and approximately $300\,\mu$m galvanometer displacement are taken from Sec.~II of the author preprint arXiv:2506.15633v1; apparatus details are further described in Appendix~A. Those apparatus descriptions have not been checked against the final published supplementary material. The waist, actuator response and command limits in Table~\ref{tab:parameters} are simulation assumptions.'''
s=s.replace(old+'\n\n','') if new in s else s.replace(old,new)
limitation=r'''The numerical comparisons use parameter-family adaptations rather than complete author-code reproductions. In particular, the Wang adaptation fixes depth and changes the uncertainty model, whereas Wang et al. v1 includes joint center--depth optimization and paired noise evaluation. Equal-budget comparisons therefore characterize the declared executable families rather than establish superiority over the full literature algorithms. The crossover follows a standard symmetric-risk expansion; its contribution here is an operational selection rule with tested scope. Local finite-basis searches supply constructive candidates and achieved bounds, while experimental use requires a calibrated hardware model.'''
anchor='The one-pole model captures lag and smoothing'
if limitation not in s:s=s.replace(anchor,limitation+'\n\n'+anchor,1)
old='The central result is a conditional policy-selection rule:'
new='The decision table specifies the inputs, validity gate, direct-evaluation fallback and target check for selecting from a fixed library. Reoptimization changes the candidates and requires repeating that assessment. The central result is a conditional policy-selection rule:'
if new not in s:s=s.replace(old,new,1)
s=s.replace('v1.0.1-review','v1.0.3-review').replace('v1.0.2-review','v1.0.3-review')
start=s.index(r'\begin{thebibliography}');prefix=s[:start]
order=list(dict.fromkeys(k for group in re.findall(r'\\cite\{([^}]+)\}',prefix) for k in group.split(',')))
entries={m.group(1):m.group(0).rstrip() for m in re.finditer(r'\\bibitem\{([^}]+)\}.*?(?=\\bibitem|\\end\{thebibliography\})',s,re.S)}
assert set(order)<=set(entries)
s=prefix+'\\begin{thebibliography}{99}\n'+'\n'.join(entries[k] for k in order)+'\n\\end{thebibliography}\n\\end{document}\n'
p.write_text(s,encoding='utf-8')

p=ROOT/'paper/boundary_results.tex';s=p.read_text(encoding='utf-8')
a=s.index(r'\subsection{Quantitative selection procedure}');b=s.index(r'\section{Feasibility and performance bounds}',a)
section=r'''\subsection{Quantitative selection procedure}
Inputs are two fixed commands, the calibrated or assumed actuator model and its limits, local depth responses, the declared uncertainty distribution and a mean-infidelity target $\epsilon$. Table~\ref{tab:selection} gives the decision procedure. A threshold screens which candidate to validate; target satisfaction is established by the full risk. An unavailable or invalid threshold is an instruction to evaluate risks directly, not a rejection of the task.
\begin{table}[!htbp]\centering\small
\caption{Fixed-library policy selection. Statistical intervals, when used, must refer to the same pair and uncertainty distribution.}\label{tab:selection}
\begin{tabular}{p{0.14\linewidth}p{0.77\linewidth}}\toprule
Stage & Action and output\\\midrule
1. Feasibility & Check realized commands and endpoints against the actuator and command constraints. Retain feasible candidates; if neither is available, report an unresolved library task.\\
2. Local response & Compute nominal risks and local depth derivatives, including preparation and target dependence, to obtain $\Delta_0$ and $\Delta_2$.\\
3. Validity gate & For positive coefficients and an already validated small-error range, estimate $\sigma_c^2=6\Delta_0/\Delta_2$ under the uniform-halfwidth convention. Use its side of the threshold to nominate a candidate. Otherwise evaluate both full risks.\\
4. Verification & Evaluate the nominee by full Gaussian dynamics at the requested uncertainty and require $R_i\le\epsilon$. Check both risks if the higher-order diagnostic fails, the ranking is unresolved or the target is missed. A posteriori residuals require those full risks; they are not a free advance certificate.\\\bottomrule
\end{tabular}\end{table}
The output is a validated candidate meeting the target, an unresolved ranking, or no available candidate meeting the target. For statistical comparisons, use matched paired samples and intervals; a zero-crossing interval leaves the advantage unresolved. Reoptimization is a separate action: it changes the candidates and their risk boundaries, so feasibility, local response and full-risk assessment must be repeated. A library-level failure does not establish that all admissible controls fail.

'''
s=s[:a]+section+s[b:];p.write_text(s,encoding='utf-8')
print('Operational selection, concise introduction and source-specific provenance applied.')
