"""Literature positioning, focused supplement and truthful release status."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1];paper=ROOT/'paper'
NEW=r'''\bibitem{sta_review} D. Gu\'ery-Odelin et al., Shortcuts to adiabaticity: concepts, methods, and applications, Rev. Mod. Phys. \textbf{91}, 045001 (2019), \href{https://doi.org/10.1103/RevModPhys.91.045001}{doi:10.1103/RevModPhys.91.045001}.
\bibitem{ruschhaupt} A. Ruschhaupt, X. Chen, D. Alonso and J. G. Muga, Optimally robust shortcuts to population inversion in two-level quantum systems, New J. Phys. \textbf{14}, 093040 (2012), \href{https://doi.org/10.1088/1367-2630/14/9/093040}{doi:10.1088/1367-2630/14/9/093040}.
\bibitem{lu_noise} X.-J. Lu et al., Fast shuttling of a trapped ion in the presence of noise, Phys. Rev. A \textbf{89}, 063414 (2014), \href{https://doi.org/10.1103/PhysRevA.89.063414}{doi:10.1103/PhysRevA.89.063414}.
\bibitem{green} T. J. Green, J. Sastrawan, H. Uys and M. J. Biercuk, Arbitrary quantum control of qubits in the presence of universal noise, New J. Phys. \textbf{15}, 095004 (2013), \href{https://doi.org/10.1088/1367-2630/15/9/095004}{doi:10.1088/1367-2630/15/9/095004}.
\bibitem{li_ensemble} J.-S. Li and N. Khaneja, Control of inhomogeneous quantum ensembles, Phys. Rev. A \textbf{73}, 030302(R) (2006), \href{https://doi.org/10.1103/PhysRevA.73.030302}{doi:10.1103/PhysRevA.73.030302}.
\bibitem{glaser} S. J. Glaser et al., Training Schr\"odinger's cat: quantum optimal control, Eur. Phys. J. D \textbf{69}, 279 (2015), \href{https://doi.org/10.1140/epjd/e2015-60464-1}{doi:10.1140/epjd/e2015-60464-1}.
\bibitem{motzoi} F. Motzoi, J. M. Gambetta, S. T. Merkel and F. K. Wilhelm, Optimal control methods for rapidly time-varying Hamiltonians, Phys. Rev. A \textbf{84}, 022307 (2011), \href{https://doi.org/10.1103/PhysRevA.84.022307}{doi:10.1103/PhysRevA.84.022307}.
\bibitem{hincks} I. N. Hincks, C. Granade, T. W. Borneman and D. G. Cory, Accounting for classical hardware in the control of quantum devices, Phys. Rev. Applied \textbf{4}, 024012 (2015), \href{https://doi.org/10.1103/PhysRevApplied.4.024012}{doi:10.1103/PhysRevApplied.4.024012}.
\bibitem{riviello} G. Riviello et al., Searching for quantum optimal controls under severe constraints, Phys. Rev. A \textbf{91}, 043401 (2015), \href{https://doi.org/10.1103/PhysRevA.91.043401}{doi:10.1103/PhysRevA.91.043401}.
\bibitem{whitty} C. Whitty, A. Kiely and A. Ruschhaupt, Quantum control via enhanced shortcuts to adiabaticity, Phys. Rev. Research \textbf{2}, 023360 (2020), \href{https://doi.org/10.1103/PhysRevResearch.2.023360}{doi:10.1103/PhysRevResearch.2.023360}.
'''
INTRO=r'''Movable optical tweezers support programmable neutral-atom geometries, but a waveform with excellent nominal fidelity can lose its advantage after actuator distortion or trap uncertainty. The operating decision is which executable waveform to use for a specified uncertainty distribution and error target.

Shortcuts to adiabaticity (STA) combine inverse engineering and optimization to suppress final excitation \cite{sta_review,chen}. Harmonic transport admits frequency-domain cancellation conditions that can be made robust to spring-constant errors \cite{guery}. Transport sensitivity to spring-constant and position noise, including slow drifts, has already been analyzed perturbatively \cite{lu_noise}; local sensitivity minimization also underlies robust two-level STA \cite{ruschhaupt}. Filter-function treatments relate controlled qubit errors to time-dependent noise spectra \cite{green}. These results establish that perturbative sensitivity analysis and robustness-oriented waveform design are established tools.

Ensemble control treats parameter dispersion across a family of quantum systems \cite{li_ensemble}, within a broad quantum optimal-control framework \cite{glaser}. Hardware-aware optimization incorporates classical transfer distortions and robustness into pulse design \cite{hincks}; fine time discretization can represent filtering and fast Hamiltonian variation \cite{motzoi}. Constraints on amplitude, duration and search dimension can obstruct optimization \cite{riviello}. Our one-pole command model and its inverse are consequently a specified hardware construction within this established framework, rather than a new general compensation method.

Finite-depth transport also has an established literature. Enhanced STA corrects protocols derived from approximate Hamiltonians, with Gaussian optical transport among its applications \cite{whitty}. Finite-temperature Gaussian optimization and transfer between moving and static tweezers address further effects absent from ideal harmonic transport \cite{pagano,cicali}. Recent noise-aware basis transport \cite{wang} provides another relevant comparison. We do not identify our parameter-family adaptations with complete reproductions of these algorithms.

The question addressed here is the conditional choice between two already executable waveforms. Our second-order formula is the standard symmetric-risk expansion; the physical content is the competition between residual nominal excitation and the total depth sensitivity, including depth-dependent preparation and the final target. Compared with harmonic cancellation or qubit noise-spectrum filtering, the decision is evaluated in a finite-depth Gaussian well, over a constrained candidate library and a shot-static depth distribution. A measured higher-order sign margin, direct Gaussian risks and an absolute error target delimit where that choice is justified. The formula neither constructs an optimal pulse nor replaces a transfer-function calibration or a full noise-spectrum analysis.

The contribution is the combined, quantitatively tested selection procedure: a coefficient map across distance, duration and bandwidth; explicit high-order failures; prospectively frozen tests at three selected new tasks; and resource-matched exploratory comparisons. Inverse feasibility and time brackets support its physical interpretation. We claim conditional policy selection in the stated model, with no priority claim for perturbation theory, ensemble optimization or actuator inversion. The local ytterbium model is motivated by Ref.~\cite{li}.'''
p=paper/'manuscript.tex';s=p.read_text(encoding='utf-8')
a=s.index('\\section{Introduction}')+len('\\section{Introduction}');b=s.index('\\section{Physical model and constraints}',a)
s=s[:a]+'\n'+INTRO+'\n\n'+s[b:]
s=s.replace(r'\cite{pagano,cicali}',r'\cite{pagano,zenodo,cicali}',1)
for key in re.findall(r'\\bibitem\{([^}]+)\}',NEW):
    s=re.sub(r'\\bibitem\{'+key+r'\}.*?(?=\\bibitem|\\end\{thebibliography\})','',s,flags=re.S)
s=s.replace('\\begin{thebibliography}{10}','\\begin{thebibliography}{99}')
s=s.replace('\\end{thebibliography}',NEW+'\\end{thebibliography}')
# Later editorial layers restore their own citations and entries.
s=re.sub(r'\\bibitem\{hwang\}.*?(?=\\bibitem|\\end\{thebibliography\})','',s,flags=re.S)
start=s.index('\\begin{thebibliography}');prefix=s[:start]
order=list(dict.fromkeys(k for group in re.findall(r'\\cite\{([^}]+)\}',prefix) for k in group.split(',')))
entries={m.group(1):m.group(0).rstrip() for m in re.finditer(r'\\bibitem\{([^}]+)\}.*?(?=\\bibitem|\\end\{thebibliography\})',s,re.S)}
assert set(order)<=set(entries)
s=prefix+'\\begin{thebibliography}{99}\n'+'\n'.join(entries[k] for k in order)+'\n\\end{thebibliography}\n\\end{document}\n'
s=s.replace('X. Chen et al., Phys. Rev. A','X. Chen et al., Optimal trajectories for efficient atomic transport without final excitation, Phys. Rev. A') if 'Optimal trajectories for efficient atomic transport' not in s else s
s=s.replace('C. Cicali et al., Phys. Rev. Applied','C. Cicali et al., Fast neutral-atom transport and transfer between optical tweezers, Phys. Rev. Applied') if 'Fast neutral-atom transport and transfer between optical tweezers' not in s else s
a=s.index('\\section*{Data and code availability}');b=s.index('\\begin{thebibliography}',a)
s=s[:a]+r'''\section*{Data and code availability}
The local reproducibility release \texttt{v1.0.1-review} contains the source, frozen baseline inputs and controls, scenario seeds, raw result arrays, plotting scripts and an integrity manifest. Python 3.12.10 and the exact dependency versions are recorded in \texttt{requirements-lock.txt}. The command \texttt{python experiments/reproduce\_major\_revision.py --check-only} verifies the supplied record; omitting \texttt{--check-only} resumes the numerical and reporting pipeline, and \texttt{--fresh} archives the current revision outputs before recomputation from the supplied frozen baseline inputs. The SM describes the numerical scope. At the time of this draft, this release has not been deposited in a public repository and has no public URL or DOI. A verified public record must be added before submission; no public availability is asserted here.

% Author identities, affiliations, correspondence, funding, competing interests
% and contribution declarations remain deliberately unfilled at the author's request.
'''+s[b:]
s=re.sub(r'\\keywords\{[^\n]+\}\n*','',s)
s=s.replace('\\begin{abstract}',r'\keywords{optical tweezers, atomic transport, robust quantum control, shortcuts to adiabaticity, actuator constraints}'+'\n\n'+r'\begin{abstract}',1)
p.write_text(s,encoding='utf-8')

p=paper/'supplement.tex';s=p.read_text(encoding='utf-8')
a=s.find('\\section{Public-source comparison audit and historical diagnostics}')
if a>=0:
    b=s.index('\\section{Reproduction and remaining scope}',a)
    section=s[a:b]
    archive=ROOT/'docs/research_history';archive.mkdir(parents=True,exist_ok=True)
    # Preserve the original section on first extraction, never overwrite it with a summary.
    target=archive/'excluded_historical_supplement.tex'
    if not target.exists():target.write_text(section,encoding='utf-8')
    s=s[:a]+s[b:]
s=s.replace('The unresolved external author-code replay is explicitly retained as an access/reproduction limitation rather than a claim about the source paper.','External author-code replay limitations and superseded pilot figures are retained only in the accompanying research-history records; they are not evidence for the final comparisons.')
s=s.replace('The earlier extension and pilot entry points remain separate.','The earlier extension and pilot entry points remain separate research records and are not part of the formal supplementary analysis.')
p.write_text(s,encoding='utf-8')

for name in ['manuscript.tex','supplement.tex']:
    p=paper/name;s=p.read_text(encoding='utf-8')
    s=s.replace(r'\fancyhead[L]{\small\sffamily Quantum Science and Technology}',r'\fancyhead[L]{}')
    s=s.replace(r'\fancyhead[R]{\small Research manuscript}',r'\fancyhead[R]{}')
    if r'\pagestyle{plain}' not in s:s=s.replace(r'\fancyhead[L]{}',r'\pagestyle{plain}'+'\n'+r'\fancyhead[L]{}',1)
    s=re.sub(r'\n{3,}','\n\n',s)
    p.write_text(s,encoding='utf-8')
print('18-reference positioning, focused supplement, keywords and neutral headers applied.')
