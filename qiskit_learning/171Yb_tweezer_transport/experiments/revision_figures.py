"""Six main figures plus independent supplementary tables; no manuscript claims inferred from plots."""
from revision_core import *
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap,BoundaryNorm
from matplotlib.patches import Patch,Rectangle
from matplotlib.lines import Line2D

def read(name):return json.loads((REV/name).read_text())
phase=read('phase_risks.json');budget=read('equal_budget_curves.json');multi=read('multistart_summary.json')
for row in budget:row['statistics']=tail_statistics(row['errors'])
write('equal_budget_curves.json',budget)
raw_budget=read('budget_runs.json')
for row in raw_budget:
    if 'test_errors' in row:row['test_statistics']=tail_statistics(row['test_errors'])
write('budget_runs.json',raw_budget)
checks=read('phase_root_validation.json');conv=read('pointwise_convergence.json');thermal=read('thermal_domain_convergence.json')
assert len(phase)==36 and len(budget)==36 and len(multi)==12
FIG=ROOT/'results/figures';TABLE=ROOT/'paper/revision_tables';TABLE.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':8,'axes.titlesize':8,'axes.labelsize':8,'savefig.dpi':600,'axes.spines.top':False,'axes.spines.right':False})
from artwork_style import apply
apply()
def figsave(name,rect=None):
    from matplotlib.text import Text
    from artwork_style import panel_labels
    if name not in ['main3_gaussian_regions']:panel_labels(plt.gcf())
    plt.gcf().tight_layout(rect=rect) if rect else plt.gcf().tight_layout()
    plt.savefig(FIG/(name+'.png'),bbox_inches='tight',dpi=600)
    plt.savefig(FIG/(name+'.svg'),bbox_inches='tight')
    plt.savefig(FIG/(name+'.eps'),bbox_inches='tight',dpi=600)
    plt.close()

# Main 2: use a compact, colour-blind-safe legend: colour is the control family,
# line style is the training objective.
f,axes=plt.subplots(1,2,figsize=(6,2.8))
family_style=[('poly','Polynomial','#0072B2'),('sinc','Sinc basis','#D55E00'),('wang17','17-parameter basis','#009E73')]
for T,ax in zip([8.,12.],axes):
  for family,_,color in family_style:
    for robust in [False,True]:
      rr=sorted([r for r in budget if r['T']==T and r['family']==family and r['robust']==robust],key=lambda r:r['per_start_cap'])
      ax.semilogy([r['total_allocated_sweeps'] for r in rr],[r['statistics']['mean'] for r in rr],
                   marker='o' if robust else 's',ls='--' if robust else '-',color=color,label=f'{family} '+('R' if robust else 'N'))
  ax.set(xlabel='Allowed dynamics sweeps\n(five starts)',ylabel='Mean held-out infidelity',title=rf'$\omega_0T={T:g},\ b/\omega_0=2$')
family_handles=[Line2D([],[],color=color,lw=2,label=label) for _,label,color in family_style]
objective_handles=[Line2D([],[],color='#303030',lw=2,ls='-',label='Nominal training'),
                   Line2D([],[],color='#303030',lw=2,ls='--',label='Ensemble training')]
for i,ax in enumerate(axes):
    title=ax.get_title()
    ax.set_title('')
    ax.set_title('('+chr(97+i)+') '+title,loc='left')
f.legend(handles=family_handles+objective_handles,ncol=3,fontsize=7,loc='upper center',bbox_to_anchor=(.5,1.01))
figsave('main2_budget',rect=(0,0,1,.84))

# Main 3: sampled Gaussian policy regions, with unresolved/tie/poor-quality states explicit.
SIGMAS=[0,.005,.01,.02,.04,.08,.12];mapping={'nominal':0,'robust':1,'tie':2,'unresolved':3}
cmap=ListedColormap(['#b4d5ed','#f3bf8a','#d7d7d7','#ffffff'])
f,axes=plt.subplots(3,3,figsize=(10,9),sharex=True,sharey=True)
for i,scale in enumerate([.5,1.,2.]):
  for j,T in enumerate([8.,12.,16.]):
    ax=axes[i,j];matrix=np.empty((7,4),int)
    for col,bw in enumerate([.5,1,2,4]):
        row=next(r for r in phase if r['scale']==scale and r['T']==T and r['bw']==bw)
        matrix[:,col]=[mapping[v] for v in row['region']]
        if row['status']=='evaluated':
            for k in range(7):
                if min(row['risks'][0][k],row['risks'][1][k])>.01:
                    ax.add_patch(Rectangle((col-.5,k-.5),1,1,fill=False,hatch='///',edgecolor='#777777',lw=0,zorder=3))
            for root in row['direct_roots']:ax.plot(col,np.interp(root,SIGMAS,np.arange(7)),'kx',ms=6,zorder=4)
    ax.imshow(matrix,origin='lower',cmap=cmap,vmin=-.5,vmax=3.5,aspect='auto')
    ax.set_title(rf'$L/w={scale:g},\ \omega_0T={T:g}$',fontsize=11)
    ax.set_xticks(range(4),['0.5','1','2','4']);ax.set_yticks(range(7),['0','0.5','1','2','4','8','12'])
f.supxlabel(r'Actuator bandwidth $b/\omega_0$ (sampled values)');f.supylabel('Uniform depth-error halfwidth (%) — sampled rows')
f.legend(handles=[Patch(fc=cmap(i),label=l) for i,l in enumerate(['Nominal lower risk','Robust lower risk','Numerical tie','No feasible pair found'])]+
                 [Patch(fc='white',hatch='///',label='Both mean errors > 0.01')],loc='upper center',ncol=3,fontsize=9,bbox_to_anchor=(.5,1.025))
f.tight_layout(rect=(.02,.02,1,.96));figsave('main3_gaussian_regions')

# Main 4: quantitative small-error prediction and its failure at large distance/noise.
old=json.loads((OUT/'strategy_switches.json').read_text())[0]
f,axes=plt.subplots(1,2,figsize=(10,3.8))
for j,(field,label,color) in enumerate([('nominal_risk','Nominal','#2369a1'),('robust_risk','Robust','#c75b12')]):
    rr=[r for r in old['curve'] if r['sigma']<=.04]
    axes[0].semilogy([r['sigma']*100 for r in rr],[r[field] for r in rr],'o',color=color,label=label+' Gaussian')
    ss=np.linspace(0,.04,200);app=old['nominal_errors'][j]+ss*ss*old['curvatures']['0.002'][j]/6
    axes[0].semilogy(ss*100,np.maximum(app,1e-12),'--',color=color,label=label+' quadratic')
axes[0].set(xlabel='Depth-error halfwidth (%)',ylabel='Mean infidelity',title=r'$L/w=1,\ \omega_0T=12,\ b/\omega_0=2$');axes[0].legend(fontsize=8)
for scale,marker in [(.5,'o'),(1.,'s'),(2.,'^')]:
    rr=[r for r in phase if r.get('direct_roots') and r['scale']==scale]
    axes[1].scatter([r['direct_roots'][0]*100 for r in rr],[r['predicted_sigma']*100 for r in rr],marker=marker,label=f'L/w={scale:g}')
axes[1].plot([0,18],[0,18],'k--',lw=1);axes[1].set(xlabel='Direct Gaussian crossing (%)',ylabel='Quadratic prediction (%)',title='Agreement has a finite validity range');axes[1].legend(fontsize=8)
f.tight_layout();figsave('main4_criterion')

# Main 5 reuses verified fixed-hardware boundary data, redesigned as three compact panels.
front=json.loads((OUT/'frontier_runs.json').read_text())+json.loads((OUT/'frontier_refined_runs.json').read_text())
corr=json.loads((OUT/'inverse_feasibility_corridor.json').read_text());brackets=json.loads((OUT/'performance_brackets.json').read_text())
f,axes=plt.subplots(3,1,figsize=(6,6.6))
for bw,color in zip([.5,1,2,4],['#0072B2','#D55E00','#009E73','#CC79A7']):
    xs=sorted(set(r['duration'] for r in front if r['bandwidth']==bw));selected=[]
    for T in xs:
        rr=[r for r in front if r['duration']==T and r['bandwidth']==bw and not r['robust'] and r['audit']['feasible']]
        if rr:selected.append(min(rr,key=lambda r:r['objective']))
    axes[0].semilogy([r['duration'] for r in selected],[r['nominal_refined']['error'] for r in selected],'-o',color=color,label=rf'$b/\omega_0={bw:g}$',ms=3)
axes[0].axvline(4.6,color='black',ls='--');axes[0].set(xlabel=r'$\omega_0T$',ylabel='Achieved infidelity',title='(a) Achieved fixed controls');axes[0].legend(fontsize=7)
for epsilon in [.01,.001,.0001]:
    rr=[r for r in brackets if r['epsilon']==epsilon]
    axes[1].plot([r['bandwidth'] for r in rr],[r['achieved_time_upper'] for r in rr],'-o',label=rf'$\epsilon={epsilon:g}$',ms=3)
rr=[r for r in brackets if r['epsilon']==.01]
axes[1].fill_between([r['bandwidth'] for r in rr],4.6,[r['achieved_time_upper'] for r in rr],color='#eeeeee',zorder=0)
axes[1].text(2.5,5.6,'Unclosed time bracket',fontsize=7,color='#555555')
axes[1].axhline(4.6,color='black',ls='--',label='Necessary lower');axes[1].set(xlabel=r'$b/\omega_0$',ylabel=r'$\omega_0T$',title='(b) Necessary and achieved times');axes[1].legend(fontsize=7)
rr=[r for r in corr if r['bandwidth_transitions']];axes[2].semilogy([r['duration'] for r in rr],[r['bandwidth_transitions'][0] for r in rr],'o-')
axes[2].set(xlabel=r'$\omega_0T$',ylabel=r'Feasible $b/\omega_0$',title='(c) Specified inverse-STA path');f.tight_layout();figsave('main5_feasibility')

# Main 6: independent parameter scans and explicit digital realization.
sens=read('physical_sensitivity.json');digital=read('digital_realization.json')
f,axes=plt.subplots(1,2,figsize=(6,3.8));names=['nominal','depth_0.8','depth_1.2','waist_0.8','waist_1.2']
for j,label in enumerate(['nominal','robust']):
    rr=[next(r for r in sens if r['scenario']==name and r['strategy']==label) for name in names]
    axes[0].bar(np.arange(5)+(j-.5)*.35,[r['risk'] for r in rr],.35,label=label)
axes[0].set_yscale('log');axes[0].set_xticks(range(5),['Reference','0.8 $U_0$','1.2 $U_0$','0.8 $w$','1.2 $w$'],rotation=15);axes[0].set(ylabel='Mean infidelity',title='(a) Parameter changes; controls held fixed');axes[0].legend(fontsize=8)
for label,color in [('nominal','#2369a1'),('robust','#c75b12')]:
  for resolution,style in [(0.,'-'),(.01,'--')]:
    rr=[r for r in digital if r['strategy']==label and r['quantization_over_waist']==resolution]
    axes[1].semilogy([r['sample_period_tau'] for r in rr],[r['risk'] for r in rr],'o',ls=style,color=color,label=f'{label}, dq/w={resolution:g}')
axes[1].set(xlabel=r'Sample period $\omega_0\Delta t_s$',ylabel='Mean infidelity',title='(b) Held and quantized commands');axes[1].legend(fontsize=7)
f.tight_layout();figsave('main6_physical_scope')

# Supplementary plots: retuning and restart stability, thermal domain checks.
retuned=read('retuned_policies.json');raw=read('budget_runs.json')
f,axes=plt.subplots(1,2,figsize=(6,3.8))
for j,label in enumerate(['Frozen nominal','Frozen robust','Retuned at sigma']):axes[0].loglog([r['sigma'] for r in retuned],[r['risks_nominal_fixed_retuned'][j] for r in retuned],'o-',label=label)
axes[0].set(xlabel='Uniform depth halfwidth',ylabel='Mean infidelity',title='Retuning is a separate optimization task');axes[0].legend(fontsize=8)
positions=[];vals=[];labels=[]
for family in ['poly','sinc','wang17']:
  for robust in [False,True]:
    rr=[r for r in raw if r['duration']==12 and r['family']==family and r['robust']==robust and 'test_statistics' in r]
    vals.append([r['test_statistics']['mean'] for r in rr]);labels.append(family+(' R' if robust else ' N'))
axes[1].boxplot(vals,tick_labels=labels,showmeans=True);axes[1].set_yscale('log');axes[1].tick_params(axis='x',rotation=25);axes[1].set(ylabel='Held-out mean infidelity',title='Five independent starts; T=12');f.tight_layout();figsave('supp_retuning_starts')
f,axes=plt.subplots(1,2,figsize=(6,3.8))
for strategy,ax in zip([0,1],axes):
  for n in [1024,1536,2048]:
    rr=next(r for r in thermal if r['strategy']==strategy and r['n']==n)
    ax.semilogx([r['temperature_uK'] for r in rr['metrics']],[r['same_state'] for r in rr['metrics']],'o-',label=f'N={n}, margin={rr["margin"]}')
  ax.set(xlabel='Conditional temperature (uK)',ylabel='Same-state probability',title=['Nominal control','Robust control'][strategy]);ax.legend(fontsize=8)
f.tight_layout();figsave('supp_thermal_convergence')

# Standalone, point-by-point supplementary tables.
def sci(value):return f'{value:.3e}'
lines=[r'\begin{longtable}{rrrrrrr}',r'\caption{Pointwise convergence at fixed controls. The domain is $[-m,L+m)$, $\Delta x=(L+2m)/N_x$ and $\Delta\tau=\mathcal T/M$. Changes are relative to the last row of each task.}\label{tab:convergence}\\',
       r'\toprule $\mathcal T$ & $\beta$ & $N_x$ & $M$ & $m$ & $1-F_0$ & $|\Delta(1-F_0)|$\\\midrule\endfirsthead',
       r'\toprule $\mathcal T$ & $\beta$ & $N_x$ & $M$ & $m$ & $1-F_0$ & $|\Delta(1-F_0)|$\\\midrule\endhead']
for task in conv:
    for run in task['runs']:lines.append(f"{task['T']:g} & {task['bw']:g} & {run['n']} & {run['steps']} & {run['margin']} & {sci(run['error'])} & {sci(run['absolute_change_from_finest'])} \\")
    lines.append(r'\midrule')
lines+=[r'\bottomrule\end{longtable}'];(TABLE/'convergence.tex').write_text('\n'.join(lines),encoding='utf-8')

lines=[r'\begin{longtable}{rrrrrr}',r'\caption{Crossings and second-order predictions in the fixed-policy library. All halfwidths are percentages. $\sigma_v$ is the largest contiguous tested halfwidth satisfying the declared risk-approximation tolerance.}\label{tab:crossings}\\',
       r'\toprule $L/w$ & $\mathcal T$ & $\beta$ & direct $\sigma_c$ & predicted $\sigma_c$ & $\sigma_v$\\\midrule\endfirsthead',
       r'\toprule $L/w$ & $\mathcal T$ & $\beta$ & direct $\sigma_c$ & predicted $\sigma_c$ & $\sigma_v$\\\midrule\endhead']
for row in phase:
    if not row.get('direct_roots'):continue
    vmax=0
    for s,valid in zip(SIGMAS,row['quadratic_valid']):
        if not valid:break
        vmax=s
    lines.append(f"{row['scale']:g} & {row['T']:g} & {row['bw']:g} & {row['direct_roots'][0]*100:.4f} & {row['predicted_sigma']*100:.4f} & {vmax*100:g} \\")
lines+=[r'\bottomrule\end{longtable}'];(TABLE/'crossings.tex').write_text('\n'.join(lines),encoding='utf-8')

lines=[r'\begin{longtable}{rllrrrr}',r'\caption{Risk at 240 allowed sweeps per start, using training-selected restart coefficients and 64 common held-out scenarios. Tail quantities are empirical estimates.}\label{tab:tails}\\',
       r'\toprule $\mathcal T$ & family & training & mean & $q_{.95}$ & CVaR$_{.95}$ & max\\\midrule\endfirsthead',
       r'\toprule $\mathcal T$ & family & training & mean & $q_{.95}$ & CVaR$_{.95}$ & max\\\midrule\endhead']
for row in budget:
    if row['per_start_cap']!=240:continue
    st=row['statistics'];lines.append(f"{row['T']:g} & {row['family']} & {'R' if row['robust'] else 'N'} & {sci(st['mean'])} & {sci(st['q95'])} & {sci(st['empirical_cvar95'])} & {sci(st['worst_sample'])} \\")
lines+=[r'\bottomrule\end{longtable}'];(TABLE/'tails.tex').write_text('\n'.join(lines),encoding='utf-8')

lines=[r'\begin{longtable}{rllrrrr}',r'\caption{Five-start stability. Failure means mean test error above 0.01 or infeasibility; resource exhaustion is separately reported and is not a physical failure.}\label{tab:starts}\\',
       r'\toprule $\mathcal T$ & family & training & best & median & fail fraction & not converged\\\midrule\endfirsthead',
       r'\toprule $\mathcal T$ & family & training & best & median & fail fraction & not converged\\\midrule\endhead']
for row in multi:lines.append(f"{row['T']:g} & {row['family']} & {'R' if row['robust'] else 'N'} & {sci(row['best_mean'])} & {sci(row['median_mean'])} & {row['failure_fraction_at_mean_error_001']:.2f} & {row['optimizer_nonconvergence_fraction']:.2f} \\")
lines+=[r'\bottomrule\end{longtable}'];(TABLE/'starts.tex').write_text('\n'.join(lines),encoding='utf-8')

lines=[r'\begin{longtable}{lrrrrrr}',r'\caption{Thermal-domain convergence. N/R identify the fixed nominal/robust controls. $S_b$ is final bound population of the numerical box, not measured survival.}\label{tab:thermal}\\',
       r'\toprule control & $N_x$ & $M$ & margin & $T_a$ (uK) & $F_{\rm same}$ & $S_b$\\\midrule\endfirsthead',
       r'\toprule control & $N_x$ & $M$ & margin & $T_a$ (uK) & $F_{\rm same}$ & $S_b$\\\midrule\endhead']
for row in thermal:
    for mt in row['metrics']:lines.append(f"{'N' if row['strategy']==0 else 'R'} & {row['n']} & {row['steps']} & {row['margin']} & {mt['temperature_uK']:g} & {mt['same_state']:.8f} & {mt['bound_population']:.8f} \\")
lines+=[r'\bottomrule\end{longtable}'];(TABLE/'thermal.tex').write_text('\n'.join(lines),encoding='utf-8')

bootstrap=[];rng=np.random.default_rng(901102)
for row in budget:
    if row['per_start_cap']!=240:continue
    a=np.array(row['errors']);draw=rng.choice(a,(2000,len(a)),replace=True)
    qs=np.quantile(draw,.95,axis=1);descending=np.sort(draw,axis=1)[:,::-1];cv=(descending[:,:3].sum(axis=1)+.2*descending[:,3])/3.2
    bootstrap.append(dict(T=row['T'],family=row['family'],robust=row['robust'],
                           mean_ci95=np.quantile(draw.mean(axis=1),[.025,.975]).tolist(),
                           q95_ci95=np.quantile(qs,[.025,.975]).tolist(),cvar95_ci95=np.quantile(cv,[.025,.975]).tolist()))
write('risk_bootstrap_intervals.json',bootstrap)
summary=dict(parameter_tasks=len(phase),evaluated_pairs=sum(r['status']=='evaluated' for r in phase),crossing_pairs=sum(bool(r.get('direct_roots')) for r in phase),
             unresolved_pairs=sum(r['status']!='evaluated' for r in phase),root_checks=len(checks),max_root_refinement_shift=max(r['relative_shift'] for r in checks),
             equal_budget_searches=len(raw),test_scenarios=64,starts_per_setting=5,
             convergence_tasks=len(conv),convergence_rows=sum(len(r['runs']) for r in conv),thermal_boxes=len(thermal),
             disclaimer='Statistics and region maps are conditional on the specified finite local-search library and uncertainty model')
write('summary.json',summary);print(json.dumps(summary,indent=2))
# Every numerical longtable row must end in a TeX double backslash.
slash=chr(92)
for path in TABLE.glob('*.tex'):
    lines=path.read_text(encoding='utf-8').splitlines()
    path.write_text('\n'.join(line+slash if line.endswith(slash) and not line.endswith(slash*2) else line for line in lines)+'\n',encoding='utf-8')
