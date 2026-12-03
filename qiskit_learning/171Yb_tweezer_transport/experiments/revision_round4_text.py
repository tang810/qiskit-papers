"""Cost interpretation, target-based utility and official IOP template layer."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1];paper=ROOT/'paper';rev=ROOT/'results/major_revision'
cost=json.loads((rev/'criterion_cost_benchmark.json').read_text());m=cost['medians']
def block(s,name,body,anchor):
    a='% ROUND4 '+name+' BEGIN';b='% ROUND4 '+name+' END'
    s=re.sub(re.escape(a)+r'.*?'+re.escape(b)+r'\n*','',s,flags=re.S)
    assert anchor in s
    return s.replace(anchor,a+'\n'+body+'\n'+b+'\n'+anchor,1)
p=paper/'boundary_results.tex';s=p.read_text(encoding='utf-8')
body=r'''\subsection{Computational role and target-based utility}
The criterion explains the competition between nominal excitation and sensitivity; it also provides a local surrogate once two executable controls have been obtained. It does not avoid control optimization. We compare its marginal evaluation cost with direct scanning on the first new task, holding both controls, the $1024$-point/$2400$-step solver and stationary-state cache fixed. One propagated state at one depth counts as one forward trajectory even when trajectories are evaluated in a batch. The recorded local protocol uses seven depth values per control (14 trajectories); a single curvature stencil alone would require six, but that cheaper protocol is not the reported validation.

\begin{table}[ht]\centering\small
\caption{Retrospective marginal cost on the first new task. Times are medians of three warm-cache repetitions on one workstation. Training and finer-grid validation are common or separate costs, excluded here. Counts are executed forward trajectories, not batch calls.}\label{tab:cost}
\begin{tabular}{lrr}\toprule
Evaluation stage & Trajectories & Time (s)\\\midrule
LOCALROW
SCANROW
ROOTROW
\bottomrule\end{tabular}\end{table}

The scan evaluates seven halfwidths using 11-node quadrature for each control; direct Brent refinement makes five additional risk-difference calls. Thus the recorded scan plus root search uses 264 forward trajectories, compared with 14 for the local forecast. Batched execution gives a measured marginal speed ratio near SPEED, rather than the trajectory-count ratio. This comparison uses the implemented scanner without memoizing repeated quadrature nodes: reusing the zero node reduces the seven-point scan to 122 unique trajectories. A targeted direct comparison at one known halfwidth needs only 22, and a better cached/adaptive search could narrow the cost difference. These measurements are not an algorithm-independent complexity advantage.

Both approaches share four training searches for this task, totaling 312 forward/adjoint sweeps on the coarser optimization grid; their archived cumulative training time is approximately 11.65 s. That historical timing is not added to the new workstation timing as a controlled end-to-end benchmark. The local threshold differs from the independently refined Gaussian root by 0.014\%; the direct coarse-to-fine root shift is 0.004\%. Direct risks remain necessary to establish the approximation's domain and to validate an absolute fidelity requirement. The main contribution is the physical interpretation and a reusable local selection rule; the measured cost reduction is a conditional practical benefit after training, not a substitute for the validation cost already incurred in this study.

For a performance requirement, the winner matters only if it reaches the target. At $(L/w,\mathcal T,\beta)=(0.75,12,2)$ and $\sigma=0.04$, the directly integrated nominal and ensemble mean infidelities are approximately $4.72\times10^{-4}$ and $6.08\times10^{-5}$, respectively: an approximately 7.8-fold reduction (87\%). For a mean-infidelity target of $10^{-4}$, the ensemble policy passes and the nominal policy fails within this fixed pair and model. This is a policy-level target assessment, not a proof that all nominally optimized policies are infeasible. The crossover forecast indicates which candidate to examine; the full Gaussian risks, not the second-order crossing alone, establish target satisfaction.'''
body=body.replace('LOCALROW',f'Local forecast & 14 & {m["local_seconds"]:.2f} '+r'\\')
body=body.replace('SCANROW',f'Seven-point direct scan & 154 & {m["scan_seconds"]:.2f} '+r'\\')
body=body.replace('ROOTROW',f'Additional direct root search & 110 & {m["root_seconds"]:.2f} '+r'\\')
body=body.replace('SPEED',f'{(m["scan_seconds"]+m["root_seconds"])/m["local_seconds"]:.1f}')
s=block(s,'COST',body,'\\subsection{Fixed-policy choice versus uncertainty-specific retuning}')
p.write_text(s,encoding='utf-8')
for name in ['manuscript.tex','supplement.tex']:
    p=paper/name;s=p.read_text(encoding='utf-8')
    s=re.sub(r'\\documentclass(?:\[[^\]]*\])?\{[^}]+\}',r'\\documentclass[12pt]{iopjournal}',s,count=1)
    s=re.sub(r'\\usepackage\[margin=[^\]]+\]\{geometry\}\n','',s)
    s=s.replace('amsmath,amssymb,graphicx,booktabs,longtable,hyperref','amsmath,amssymb,booktabs,longtable')
    # IOP title commands typeset immediately, so they must occur in the document.
    title=re.search(r'\\title\{([^\n]+)\}',s).group(0)
    s=s.replace(title,'',1).replace('\\author{}','').replace('\\date{}','').replace('\\maketitle','')
    s=re.sub(r'\n{3,}','\n\n',s)
    s=s.replace('\\begin{document}','\\begin{document}\n'+title+'\n',1)
    # Remove old layer before reconstructing, including any shifted title placement.
    s=re.sub(r'% ROUND4 FORMAT BEGIN.*?% ROUND4 FORMAT END\n*','',s,flags=re.S)
    formatting=r'''% ROUND4 FORMAT BEGIN
\fancyhead[L]{\small\sffamily Quantum Science and Technology}
\fancyhead[R]{\small Research manuscript}
\setlength{\headheight}{15pt}
\setlength{\emergencystretch}{2em}
\setlength{\tabcolsep}{3pt}
% Author metadata deliberately awaits the author's details; no submission is implied.
% ROUND4 FORMAT END
'''
    s=s.replace('\\begin{document}',formatting+'\\begin{document}',1)
    # Give long unbreakable compound descriptions natural word breaks.
    s=s.replace('17-variable auxiliary/residual basis','17-variable auxiliary and residual basis')
    s=s.replace('independent nine-node evaluation','independent nine-node evaluation')
    if name=='manuscript.tex':
        s=s.replace('Three new parameter tasks test forecasts frozen before broad-uncertainty validation, with prediction errors and numerical refinement reported explicitly.', 'Three selected new tasks test forecasts frozen before broad-uncertainty validation. Their local predictive accuracy does not establish universal generalization.')
        cost_sentence='The main value is a physical interpretation of strategy choice, with a measured marginal evaluation saving after training.'
        s=re.sub(re.escape(cost_sentence)+r'\s*','',s)
        s=s.replace('The central result is a conditional policy-selection rule:',cost_sentence+' The central result is a conditional policy-selection rule:',1)
    p.write_text(s,encoding='utf-8')
print('Cost and target-utility discussion added; official IOP class applied in place.')
