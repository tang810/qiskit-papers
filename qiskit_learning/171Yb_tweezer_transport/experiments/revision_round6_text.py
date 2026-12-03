"""Keep result floats local and emphasize conditional physics, not generic speedup."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'paper/manuscript.tex';s=p.read_text(encoding='utf-8')
if r'\usepackage[section]{placeins}' not in s:
    s=s.replace(r'\usepackage{amsmath,amssymb,booktabs,longtable}',r'\usepackage{amsmath,amssymb,booktabs,longtable}'+'\n'+r'\usepackage[section]{placeins}')
a=s.index(r'\begin{abstract}');b=s.index(r'\end{abstract}',a)
s=s[:a]+r'''\begin{abstract}
Finite actuator bandwidth and trap-depth uncertainty can reverse the ranking of optical-tweezer transport controls. In full one-dimensional finite-depth Gaussian dynamics, we identify the competition between the residual nominal excitation penalty $\Delta_0$ of an executable ensemble-trained waveform and its depth-error curvature gain $\Delta_2$. Their balance gives the conditional threshold $\sigma_c^2=6\Delta_0/\Delta_2$, supplemented by a higher-order sign-margin test. We find 15 crossovers among 32 feasible policy pairs. Short-duration training can worsen depth sensitivity, whereas longer duration can permit a compensating curvature gain; faster actuation need not lower the threshold because the nominal penalty can increase more rapidly than the gain. Forecasts frozen before broad-risk validation at three selected new tasks correctly identify two local crossings and one sampled no-crossing case. The two threshold errors are approximately 0.014\% and 0.417\%. At one task, switching policies reduces mean motional infidelity from $4.72\times10^{-4}$ to $6.08\times10^{-5}$, changing whether a $10^{-4}$ target is met. Resource-matched exploratory comparisons and feasibility brackets support this conditional selection procedure. Its predictive scope is the validated small-error response of fixed feasible policies, rather than a universal ranking or globally optimal transport frontier.
'''+s[b:]
s=s.replace('The main value is a physical interpretation of strategy choice, with a measured marginal evaluation saving after training. The central result is a conditional policy-selection rule:', 'The central result is a conditional policy-selection rule:')
s=s.replace(r'\label{start:references}'+'\n','')
s=re.sub(r'(?:\\FloatBarrier\s*|\\clearpage\s*)*(?=\\begin\{thebibliography\})', lambda m:r'\FloatBarrier'+'\n'+r'\clearpage'+'\n', s, count=1)
if r'\label{start:references}' not in s:s=s.replace(r'\begin{thebibliography}',r'\label{start:references}'+'\n'+r'\begin{thebibliography}',1)
p.write_text(s,encoding='utf-8')
for name in ['manuscript.tex','boundary_results.tex']:
    p=ROOT/'paper'/name;s=p.read_text(encoding='utf-8')
    s=s.replace(r'\begin{figure}[ht]',r'\begin{figure}[!htbp]').replace(r'\begin{table}[ht]',r'\begin{table}[!htbp]')
    for label in ['regions','criterion']:
        marker=r'\label{fig:'+label+r'}\end{figure}'
        s=s.replace(marker+'\n\\FloatBarrier',marker)
        s=s.replace(marker,marker+'\n\\FloatBarrier')
    p.write_text(s,encoding='utf-8')
print('Local result floats and physics-focused abstract applied.')
