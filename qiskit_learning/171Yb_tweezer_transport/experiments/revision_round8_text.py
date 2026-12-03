"""Source-scoped nearest-neighbor distinctions and parameter provenance."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'paper/manuscript.tex';s=p.read_text(encoding='utf-8')
old=r'Recent noise-aware basis transport \cite{wang} provides another relevant comparison.'
new=r'''Experimental STA transport, including curved trajectories, has been demonstrated by Hwang et al.~\cite{hwang}. That work establishes experimental transport performance; our contribution concerns a conditional theoretical selection criterion evaluated in simulation, without an experimental STA demonstration. Recent noise-aware basis transport \cite{wang} provides a closely related optimization study.'''
s=s.replace(old,new)
paragraph=r'''The distinction from Wang et al.~\cite{wang} is specific. First, their basis-parameterized GRAPE constructs trajectory and joint center--depth controls; our decision selects one of two fixed waveforms in an actuator-feasible library. Second, we test $\sigma_c^2=6\Delta_0/\Delta_2$ and identify higher-order failures through an empirical, a posteriori sign-margin diagnostic, rather than propose a new pulse optimizer. Third, three new-task forecasts are frozen before broad-risk evaluation, and control families are compared under equal propagation allowances. The reviewed v1 reports paired noise-scenario evaluation, but not this combination of crossover forecasting, frozen new-task tests and equal-budget cross-family comparisons. These protocol differences do not establish numerical superiority over its full algorithm: our fixed-depth basis adaptation omits its joint depth optimization and uses a different uncertainty model.'''
anchor='The question addressed here is the conditional choice'
if paragraph not in s:s=s.replace(anchor,paragraph+'\n\n'+anchor,1)
waist='The operational consequence is to recalibrate the waist and actuator transfer function, recompute policy feasibility and local response coefficients, and reevaluate the risks before selecting a waveform for the measured apparatus. Robust training is conditional on that calibrated model and uncertainty ensemble; a waveform trained once is not permanently transferable across changed operating conditions.'
anchor='Digital sampling and quantization likewise require evaluation of the realized command.'
if waist not in s:s=s.replace(anchor,waist+' '+anchor,1)
provenance=r'''The Li et al. parameter values and apparatus descriptions used here are taken from the author preprint arXiv:2506.15633v1, including its appendices. They have not been cross-checked against the final published supplementary material and may differ from that version.'''
anchor='The cited apparatus uses crossed AODs'
if provenance not in s:s=s.replace(anchor,provenance+'\n\n'+anchor,1)
entry=r'''\bibitem{hwang} S. Hwang et al., Fast and reliable atom transport by optical tweezers, Optica Quantum \textbf{3}, 64--71 (2025), \href{https://doi.org/10.1364/OPTICAQ.546797}{doi:10.1364/OPTICAQ.546797}.'''
if r'\bibitem{hwang}' not in s:s=s.replace(r'\end{thebibliography}',entry+'\n'+r'\end{thebibliography}')
start=s.index(r'\begin{thebibliography}');prefix=s[:start]
order=list(dict.fromkeys(k for group in re.findall(r'\\cite\{([^}]+)\}',prefix) for k in group.split(',')))
entries={m.group(1):m.group(0).rstrip() for m in re.finditer(r'\\bibitem\{([^}]+)\}.*?(?=\\bibitem|\\end\{thebibliography\})',s,re.S)}
assert set(order)==set(entries)
s=prefix+'\\begin{thebibliography}{99}\n'+'\n'.join(entries[k] for k in order)+'\n\\end{thebibliography}\n\\end{document}\n'
p.write_text(s,encoding='utf-8')
print('Wang distinctions, experimental STA citation and calibrated-model provenance applied.')
