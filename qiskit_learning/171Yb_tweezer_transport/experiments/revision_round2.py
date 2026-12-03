"""Second review: paired inference and interpretable curvature diagnostics, no new dynamics."""
from revision_core import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch, Rectangle
from matplotlib.lines import Line2D

def read(name): return json.loads((REV/name).read_text())
phase=read('phase_risks.json'); budget=read('equal_budget_curves.json')
TABLE=ROOT/'paper/revision_tables'; FIG=ROOT/'results/figures'
rng=np.random.default_rng(2026110202)
indices=rng.integers(0,64,size=(20000,64))
def metrics(a):
    descending=np.sort(a,axis=-1)[...,::-1]
    return np.stack([a.mean(axis=-1),np.quantile(a,.95,axis=-1),a.max(axis=-1),
                    (descending[...,:3].sum(axis=-1)+.2*descending[...,3])/3.2],axis=-1)
def selected(T,family,robust):
    return next(r for r in budget if r['T']==T and r['family']==family and r['robust']==robust and r['per_start_cap']==240)
comparisons=[]
for T in [8.,12.]:
    pairs=[(family+' R - N',selected(T,family,True),selected(T,family,False)) for family in ['poly','sinc','wang17']]
    for robust in [False,True]:
        for a,b in [('sinc','poly'),('wang17','poly'),('sinc','wang17')]:
            pairs.append((a+' - '+b+(' R' if robust else ' N'),selected(T,a,robust),selected(T,b,robust)))
    for label,a,b in pairs:
        aa=np.array(a['errors']);bb=np.array(b['errors'])
        samples=metrics(aa[indices])-metrics(bb[indices]);delta=metrics(aa)-metrics(bb)
        ci=np.quantile(samples,[.025,.975],axis=0)
        result=dict(T=T,comparison=label,n=64,bootstrap_replicates=20000,
                    inference='Pointwise paired percentile bootstrap, conditional on selected fixed controls; no multiplicity correction')
        for j,key in enumerate(['mean','q95','worst_sample','empirical_cvar95']):
            lo,hi=ci[:,j]
            result[key]=dict(difference=float(delta[j]),ci95=[float(lo),float(hi)],
                             conclusion='A lower' if hi<0 else 'B lower' if lo>0 else 'unresolved')
        comparisons.append(result)
write('round2_paired_comparisons.json',comparisons)
def number(v): return f'{v:.3g}'
def interval(v): return f"{number(v['difference'])} [{number(v['ci95'][0])}, {number(v['ci95'][1])}]"
rows=[]
for r in comparisons:
    if ' R - N' in r['comparison'] or r['comparison']=='sinc - poly R':
        rows.append(f"{r['T']:g} & {r['comparison']} & {interval(r['mean'])} & {interval(r['empirical_cvar95'])} "+r'\\')
(TABLE/'paired_main.tex').write_text('\n'.join(rows)+'\n'+r'\bottomrule'+'\n',encoding='utf-8')
rows=[]
for r in comparisons:
    for key in ['mean','q95','worst_sample','empirical_cvar95']:
        rows.append(f"{r['T']:g} & {r['comparison']} & {key.replace('_', ' ')} & {interval(r[key])} & {r[key]['conclusion']} "+r'\\')
(TABLE/'paired_full.tex').write_text('\n'.join(rows)+'\n'+r'\bottomrule'+'\n',encoding='utf-8')

sigmas=np.array([0,.005,.01,.02,.04,.08,.12])
diagnostics=[]
for r in phase:
    if r['status']!='evaluated': continue
    valid=r['quadratic_valid']; end=0
    for k,v in enumerate(valid):
        if not v: break
        end=k
    predicted=r['predicted_sigma']; d0=r['delta0'];d2=r['delta2']
    supported=[]
    for k,s in enumerate(sigmas):
        D=d0-s*s*d2/6
        residual=sum(r['quadratic_residual'][k])
        supported.append(bool(valid[k] and abs(D)>residual+max(5e-7,.005*min(r['risks'][0][k],r['risks'][1][k]))))
    diagnostics.append(dict(scale=r['scale'],T=r['T'],bw=r['bw'],delta0=d0,delta2=d2,
        contiguous_valid_sigma=float(sigmas[end]),sampled_sign_supported=supported,
        predicted_crossing_inside_sampled_valid_prefix=bool(predicted is not None and predicted<=sigmas[end]),
        direct_roots=r['direct_roots']))
write('round2_curvature_diagnostics.json',diagnostics)
rows=[]
for r in diagnostics:
    rows.append(f"{r['scale']:g} & {r['T']:g} & {r['bw']:g} & {r['delta0']:.3g} & {r['delta2']:.3g} & {100*r['contiguous_valid_sigma']:.1f} "+r'\\')
(TABLE/'curvature_full.tex').write_text('\n'.join(rows)+'\n'+r'\bottomrule'+'\n',encoding='utf-8')

plt.rcParams.update({'font.size':8,'axes.titlesize':8,'axes.labelsize':8,'savefig.dpi':600,'axes.spines.top':False,'axes.spines.right':False})
from artwork_style import apply
apply()
def save(name):
    from matplotlib.text import Text
    from artwork_style import panel_labels
    if name=='main4_criterion':panel_labels(plt.gcf())
    plt.savefig(FIG/(name+'.png'),bbox_inches='tight',dpi=600)
    plt.savefig(FIG/(name+'.svg'),bbox_inches='tight')
    plt.savefig(FIG/(name+'.eps'),bbox_inches='tight',dpi=600)
    plt.close()
# Figure 3 links integrated winners to the sign-resolved quadratic approximation.
cmap=ListedColormap(['#b4d5ed','#f3bf8a','#d7d7d7','#ffffff'])
mapping={'nominal':0,'robust':1,'tie':2,'unresolved':3}
f,axes=plt.subplots(3,3,figsize=(6,5.8),sharex=True,sharey=True)
for i,scale in enumerate([.5,1.,2.]):
  for j,T in enumerate([8.,12.,16.]):
    ax=axes[i,j]; matrix=np.empty((7,4),int)
    for col,bw in enumerate([.5,1.,2.,4.]):
        r=next(r for r in phase if r['scale']==scale and r['T']==T and r['bw']==bw)
        matrix[:,col]=[mapping[v] for v in r['region']]
        if r['status']!='evaluated': continue
        d=next(v for v in diagnostics if v['scale']==scale and v['T']==T and v['bw']==bw)
        for k in range(7):
            if min(r['risks'][0][k],r['risks'][1][k])>.01:
                ax.add_patch(Rectangle((col-.5,k-.5),1,1,fill=False,hatch='///',edgecolor='#777777',lw=0,zorder=3))
            if d['sampled_sign_supported'][k]: ax.plot(col,k,'.',color='#222222',ms=4,zorder=4)
        for root in r['direct_roots']: ax.plot(col,np.interp(root,sigmas,np.arange(7)),'kx',ms=6,zorder=5)
    ax.imshow(matrix,origin='lower',cmap=cmap,vmin=-.5,vmax=3.5,aspect='auto')
    if scale==2 and T==8:
        ax.text(.5,.5,'No feasible pair\nreturned by search',ha='center',va='center',fontsize=7,transform=ax.transAxes,color='#666666')
    ax.set_title('('+chr(97+3*i+j)+') '+rf'$L/w={scale:g},\ \omega_0T={T:g}$',loc='left')
    ax.set_xticks(range(4),['0.5','1','2','4']);ax.set_yticks(range(7),['0','0.5','1','2','4','8','12'])
handles=[Patch(fc=cmap(i),label=l) for i,l in enumerate(['Nominal lower risk','Robust lower risk','Numerical tie','No feasible pair found'])]
handles += [Patch(fc='white',hatch='///',label='Both errors > 0.01'),
            Line2D([],[],marker='.',ls='',color='k',label='A posteriori sign supported'),
            Line2D([],[],marker='x',ls='',color='k',label='Direct crossing')]
f.legend(handles=handles,loc='upper center',ncol=3,fontsize=7,bbox_to_anchor=(.5,1.025))
f.supxlabel(r'Actuator bandwidth $b/\omega_0$ (sampled values)');f.supylabel('Depth-error halfwidth (%) — sampled rows')
f.tight_layout(rect=(.02,.02,1,.89));save('main3_gaussian_regions')

f,axes=plt.subplots(2,2,figsize=(6,5.3))
colors={8.:'#2369a1',12.:'#c75b12',16.:'#34804a'}
for T in [8.,12.,16.]:
  for scale,marker in [(.5,'o'),(1.,'s'),(2.,'^')]:
    rr=[r for r in diagnostics if r['T']==T and r['scale']==scale]
    axes[0,0].scatter([r['delta2'] for r in rr],[r['delta0'] for r in rr],color=colors[T],marker=marker,s=32)
axes[0,0].axvspan(-20,0,color='#eeeeee',zorder=0)
axes[0,0].axvline(0,color='k',lw=.8);axes[0,0].set_yscale('log');axes[0,0].set_xscale('symlog',linthresh=.1)
axes[0,0].set(xlabel=r'Sensitivity gain $\Delta_2$',ylabel=r'Nominal cost $\Delta_0$',title='(a) Nominal cost and sensitivity gain')
axes[0,0].legend(handles=[Line2D([],[],marker='o',ls='',color=c,label=f'T={T:g}') for T,c in colors.items()]+[Line2D([],[],marker=m,ls='',color='gray',label=f'L/w={s:g}') for s,m in [(.5,'o'),(1.,'s'),(2.,'^')]],fontsize=7,ncol=2)
if (REV/'holdout_predictions.json').exists():
    hh=read('holdout_predictions.json')
    axes[0,0].scatter([r['estimates'][1]['delta2'] for r in hh],[r['delta0'] for r in hh],marker='*',s=110,color='black',zorder=5)
for scale,marker in [(.5,'o'),(1.,'s'),(2.,'^')]:
  for inside in [True,False]:
    rr=[r for r in phase if r.get('direct_roots') and r['scale']==scale and next(d for d in diagnostics if d['scale']==scale and d['T']==r['T'] and d['bw']==r['bw'])['predicted_crossing_inside_sampled_valid_prefix']==inside]
    axes[0,1].scatter([r['direct_roots'][0]*100 for r in rr],[r['predicted_sigma']*100 for r in rr],marker=marker,edgecolors=colors[12.],facecolors=colors[12.] if inside else 'none',s=45)
axes[0,1].plot([0,18],[0,18],'k--',lw=1);axes[0,1].set(xlabel='Direct crossing (%)',ylabel='Quadratic prediction (%)',title='(b) Direct versus predicted threshold')
if (REV/'holdout_validation.json').exists():
    for h in read('holdout_validation.json'):
        pred=next(p for p in read('holdout_predictions.json') if p['scale']==h['scale'] and p['T']==h['T'] and p['bw']==h['bw'])
        if h['direct_roots'] and pred['predicted_root']:
            root=h['refinement']['root'] if h['refinement'] else h['direct_roots'][0]
            axes[0,1].plot(root*100,pred['predicted_root']*100,'k*',ms=11,zorder=5)
    axes[0,1].legend(handles=[Line2D([],[],marker='*',ls='',color='black',label='Prospective new task')],fontsize=8,loc='lower right')
rr=[next(r for r in phase if r['scale']==s and r['T']==12 and r['bw']==2) for s in [.5,1,2]]
for key,label in [('delta0',r'$\Delta_0$'),('delta2',r'$\Delta_2$')]:
    axes[1,0].semilogy([.5,1,2],[r[key]/rr[1][key] for r in rr],'o-',label=label)
axes[1,0].set(xlabel=r'Distance $L/w$',ylabel='Ratio to L/w=1 value',title=r'(c) $\omega_0T=12,\ b/\omega_0=2$');axes[1,0].legend()
r=rr[1]
for j,label in enumerate(['Nominal','Ensemble']):
    color=['#2369a1','#c75b12'][j]
    axes[1,1].semilogy(sigmas[:5]*100,r['risks'][j][:5],'o',color=color,label=label+' Gaussian')
    ss=np.linspace(0,.04,200);quad=r['r0'][j]+ss*ss*r['curvatures']['0.004'][j]/6
    axes[1,1].semilogy(ss*100,np.maximum(quad,1e-12),'--',color=color,label=label+' quadratic')
axes[1,1].set(xlabel='Depth-error halfwidth (%)',ylabel='Mean infidelity',title='(d) Small-error crossover');axes[1,1].legend(fontsize=8)
axes[1,1].axhline(1e-4,color='#777777',ls=':',lw=.7)
axes[1,1].axvline(r['direct_roots'][0]*100,color='#777777',ls=':',lw=.7)
zoom=axes[0,1].inset_axes([.10,.60,.33,.28])
for h in read('holdout_validation.json'):
    p=next(p for p in read('holdout_predictions.json') if p['scale']==h['scale'] and p['T']==h['T'] and p['bw']==h['bw'])
    if h['direct_roots'] and p['predicted_root']:
        root=h['refinement']['root'] if h['refinement'] else h['direct_roots'][0]
        zoom.plot(root*100,p['predicted_root']*100,'k*',ms=5)
zoom.plot([0,3.1],[0,3.1],'--',color='#888888',lw=.6)
zoom.set(xlim=(0,3.1),ylim=(0,3.1))
zoom.tick_params(labelsize=6);zoom.title.set_fontsize(6)
f.tight_layout();save('main4_criterion')
print('Paired inference and curvature diagnostics written: 18 comparisons, 32 policy pairs.')
for r in comparisons:
    if ' R - N' in r['comparison'] or r['comparison']=='sinc - poly R': print(r['T'],r['comparison'],r['mean'],r['empirical_cvar95'])
