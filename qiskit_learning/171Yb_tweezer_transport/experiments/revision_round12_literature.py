"""Focused literature context from audited DOI metadata; no numerical rerun."""
from pathlib import Path
import json,re,unicodedata
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'paper/manuscript.tex'
s=p.read_text(encoding='utf-8')
# Replace each marked addition on repeat runs.
s=re.sub(r'% LITERATURE12 BEGIN.*?% LITERATURE12 END\n?', '', s, flags=re.S)
def insert(anchor,text):
    global s
    assert anchor in s,anchor
    s=s.replace(anchor,'% LITERATURE12 BEGIN\n'+text+'\n% LITERATURE12 END\n'+anchor,1)
insert('Shortcuts to adiabaticity (STA)',r'''Optical tweezer arrays connect single-particle motional control with programmable Rydberg interactions and quantum information processing \cite{saffman,browaeys,kaufman_review}. Defect-free assembly in one, two and three dimensions established transport as a recurring operation in array preparation \cite{endres,barredo16,barredo18}. Coherent rearrangement subsequently enabled dynamically connected processors and logical operations \cite{bluvstein22,bluvstein24}; recent large arrays and fault-tolerant architectures further motivate reproducible movement primitives \cite{manetsch,bluvstein26}. These developments give two distinct transport requirements: an operation may preserve trap occupation while still producing motional excitation, and repeated use makes its sensitivity to the operating point relevant. We therefore formulate the selection problem in terms of an explicitly specified motional risk and target.''')
insert('Finite-depth transport studies include',r'''For transport, inverse engineering specifies a trajectory through the boundary conditions of an auxiliary motion, while optimization searches within an admissible control space \cite{torrontegui11,torrontegui_review}. Nonadiabatic neutral-atom transport and fast ion shuttling demonstrate that finite-time motion need not be vibrationally adiabatic \cite{couvert,bowler,walther}. Their confinement and actuator models differ, so the transferable principle is excitation cancellation rather than a common time threshold. Enhanced STA studies explicitly examine stability beyond an exactly solvable reference model \cite{whitty22}, and Fourier-space constraints can build robustness into linear-system transport \cite{zhang22}. This motivates asking how a nominal cancellation competes with sensitivity after the command is passed through a finite-bandwidth actuator.''')
insert('We connect the nominal excitation penalty',r'''Quantum optimal control supplies gradient and reduced-basis approaches to constructing such candidates \cite{brif,khaneja,doria,caneva,rach,koch22}. A basis restriction, a nominal bandwidth allocation and a calibrated actuator response impose different conditions: the last changes the realized trajectory entering the Hamiltonian. Likewise, ensemble training changes the optimization objective, whereas evaluating a frozen pair changes only the uncertainty average. Our criterion acts at this latter decision stage. It compares the local responses of two feasible candidates, preserving the distinction between constructing a waveform, predicting a preference and verifying the selected risk.''')
insert('Ground-state fidelity is',r'''Motional ground-state preparation is a separate experimental resource, demonstrated by resolved sideband cooling of single trapped atoms \cite{kaufman_cooling,thompson_cooling}. Tweezer control of alkaline-earth and ytterbium atoms provides related species-specific preparation and detection settings \cite{norcia,saskin}. These studies motivate keeping state preparation explicit in the model: a depth offset changes both the spectrum and the eigenstates used to define the transport task. A conditional thermal mixture probes a different initial-state question and should be interpreted separately from loading efficiency.''')
insert('The equal-budget curves in',r'''The matched scenario indices make the statistical unit a pair of errors under the same perturbation. Paired resampling retains their covariance, which can materially affect the uncertainty of a mean difference \cite{efron}. The reported intervals describe the selected fixed waveforms conditional on the sampled uncertainty model. They do not include uncertainty from selecting a new optimizer run or calibrating an apparatus; those would require additional resampling levels or separately repeated experiments.''')
insert('Stationary spectral eigenstates and midpoint',r'''The time evolution combines a spectral representation of the kinetic operator with a symmetric operator splitting \cite{feit,strang}. Spatial resolution, box size and time step control different errors: refining the time step cannot remove finite-domain distortion of a weakly bound state. We therefore compare overlaps and risk differences under separate refinements, with particular attention to values near a policy tie. This distinction matters because norm conservation alone does not resolve the sign of a small difference between two risks.''')
insert('The three boundary constructions answer',r'''Quantum speed limits constrain state evolution under specified dynamical resources \cite{deffner}; explicitly solvable minimum-time problems also depend on the Hamiltonian and available controls \cite{hegerfeldt}. A bound derived only from command velocity and acceleration omits those state-evolution requirements. Its role here is preliminary hardware screening. Conversely, an achieved Gaussian fidelity is a constructive statement about one realized control and cannot certify that all shorter admissible trajectories fail.''')
# Add checked entries, then sort the complete bibliography by first citation.
meta=json.loads((ROOT/'docs/reference_expansion_metadata.json').read_text(encoding='utf-8'))
def tex(text):
    text=unicodedata.normalize('NFKD',text).encode('ascii','ignore').decode()
    return text.replace('&',r'\&').replace('%',r'\%').replace('_',r'\_')
entries={m.group(1):m.group(0).rstrip() for m in re.finditer(r'\\bibitem\{([^}]+)\}.*?(?=\\bibitem|\\end\{thebibliography\})',s,re.S)}
for key,m in meta.items():
    assert 'error' not in m,(key,m)
    authors=m['author']; a=authors[0]
    name=' '.join(x[0]+'.' for x in a.get('given','').split())+' '+a['family']
    if len(authors)>1: name+=' et al.'
    title=m['title'][0]; journal=m['container-title'][0]
    year=m['published']['date-parts'][0][0]
    vol=m.get('volume',''); pages=m.get('page',m.get('article-number',''))
    loc=(' '+r'\textbf{'+vol+'}' if vol else '')+(', '+pages if pages else '')
    doi=m['DOI']
    entries[key]=r'\bibitem{'+key+'} '+tex(name)+', '+tex(title)+', '+tex(journal)+loc+f' ({year}), '+r'\href{https://doi.org/'+doi+'}{doi:'+doi+'}.'
a=s.index(r'\begin{thebibliography}');prefix=s[:a]
order=list(dict.fromkeys(k for group in re.findall(r'\\cite\{([^}]+)\}',prefix) for k in group.split(',')))
assert set(order)==set(entries),(set(order)-set(entries),set(entries)-set(order))
s=prefix+'\\begin{thebibliography}{99}\n'+'\n'.join(entries[k] for k in order)+'\n\\end{thebibliography}\n\\end{document}\n'
p.write_text(s,encoding='utf-8')
print('References:',len(order),'new DOI-verified entries:',len(meta))
