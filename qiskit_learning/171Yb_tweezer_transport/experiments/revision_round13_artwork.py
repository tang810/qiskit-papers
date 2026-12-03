"""Scientific figure redesign using archived data only; no new dynamics."""
from revision_core import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from artwork_style import apply, panel_labels
apply()
FIG=ROOT/'results/figures'
N,R='#0072B2','#D55E00'
def read(name):return json.loads((REV/name).read_text())
def save(f,name):
    panel_labels(f)
    f.tight_layout(pad=1.1)
    for ext in ['png','svg','eps']:f.savefig(FIG/(name+'.'+ext),dpi=600,bbox_inches='tight')
    plt.close(f)

# Fig.1: physical task, realization, measured lag, and conditional decision.
f,ax=plt.subplots(2,2,figsize=(6.5,4.7))
x=np.linspace(-1.3,2.3,600)
for q,c,label in [(0,N,'Initial well'),(1,R,'Destination')]:
    ax[0,0].plot(x,-np.exp(-2*(x-q)**2),color=c,label=label)
    ax[0,0].fill_between(x,-1,-1+.11*np.exp(-45*(x-q)**2),color=c,alpha=.25)
ax[0,0].annotate('',xy=(1,-.03),xytext=(0,-.03),arrowprops={'arrowstyle':'->','color':'#333333'})
ax[0,0].text(.5,-.12,r'$L$',ha='center')
ax[0,0].set(xlabel=r'Position $x/w$',ylabel=r'$V/U_0$',title='(a) Finite-depth transport task')
ax[0,0].legend(loc='center left',bbox_to_anchor=(.02,.5),fontsize=6.5)
ax[0,1].axis('off');ax[0,1].set_title('(b) Command-to-trap realization',loc='left')
for y,label in [(.82,'Feasible command $q_{cmd}(t)$'),(.52,'Sample / quantize / delay'),(.22,r'Actuator: $\dot q_{act}=b(q_{DAC}-q_{act})$')]:
    ax[0,1].text(.5,y,label,ha='center',va='center',fontsize=7,bbox=dict(boxstyle='round,pad=.5',fc='#edf3f8',ec='#526c80'),transform=ax[0,1].transAxes)
for y in [.67,.37]:ax[0,1].annotate('',xy=(.5,y-.05),xytext=(.5,y+.05),xycoords='axes fraction',arrowprops={'arrowstyle':'->'})
t=np.linspace(0,12,2401);q=polys(12,LREF,'sta')[0](t/12);a=execute(t,q,2)
ax[1,0].plot(t,q/LREF,color=N,label='Command')
ax[1,0].plot((t[:-1]+t[1:])/2,a/LREF,'--',color=R,label='Realized trap')
ax[1,0].set(xlabel=r'$\omega_0t$',ylabel=r'$q/L$',title=r'(c) Lag at $b/\omega_0=2$');ax[1,0].legend()
ax[1,1].axis('off');ax[1,1].set_title('(d) Fixed-library decision',loc='left')
for y,text in [(.86,'1  Screen actuator feasibility'),(.64,r'2  Estimate $\Delta_0,\Delta_2$ and $\sigma_c$'),(.42,'3  Verify full Gaussian risk'),(.20,r'4  Require $R_i\leq\epsilon$; else reassess')]:
    ax[1,1].text(.02,y,text,fontsize=8,transform=ax[1,1].transAxes)
save(f,'fig1')

# Fig.2: retain budget trajectories and reveal the paired uncertainty.
budget=read('equal_budget_curves.json');paired=read('round2_paired_comparisons.json')
families=[('poly','Polynomial',N),('sinc','Sinc basis',R),('wang17','17-parameter','#009E73')]
f,axes=plt.subplots(2,2,figsize=(6.5,5.2))
for j,T in enumerate([8.,12.]):
    ax=axes[0,j]
    for family,label,c in families:
        for robust in [False,True]:
            rows=sorted([r for r in budget if r['T']==T and r['family']==family and r['robust']==robust],key=lambda r:r['per_start_cap'])
            ax.semilogy([r['total_allocated_sweeps'] for r in rows],[r['statistics']['mean'] for r in rows],color=c,marker='o' if robust else 's',ls='--' if robust else '-',label=label if not robust else None)
    ax.set(xlabel='Allowed sweeps (five starts)',ylabel='Mean held-out infidelity',title=f'({chr(97+j)}) '+rf'$\omega_0T={T:g},\ b/\omega_0=2$')
    if j==0:ax.legend(fontsize=6.5)
    else:ax.legend(handles=[Line2D([],[],color='k',label='Nominal'),Line2D([],[],color='k',ls='--',label='Ensemble')],fontsize=6.5)
for j,(metric,title) in enumerate([('mean','Mean difference'),('empirical_cvar95',r'CVaR$_{.95}$ difference')]):
    ax=axes[1,j]
    for k,(family,label,c) in enumerate(families):
        for i,T in enumerate([8.,12.]):
            d=next(r[metric] for r in paired if r['T']==T and r['comparison']==family+' R - N')
            lo,hi=d['ci95'];v=d['difference'];y=k+(i-.5)*.24
            ax.errorbar(v,y,xerr=[[v-lo],[hi-v]],fmt='o' if i==0 else 's',color=c,mfc='white' if i==0 else c,capsize=2,ms=4)
    ax.axvline(0,color='#555555',lw=.8,ls='--');ax.set_yticks(range(3),[r[1] for r in families]);ax.invert_yaxis()
    ax.set(xlabel='Ensemble minus nominal',title=f'({chr(99+j)}) '+title)
    ax.ticklabel_format(axis='x',style='sci',scilimits=(0,0))
axes[1,0].text(.98,.05,r'$\circ:\ \omega_0T=8$'+'\n'+r'$\blacksquare:\ \omega_0T=12$',ha='right',va='bottom',transform=axes[1,0].transAxes,fontsize=6.5)
save(f,'main2_budget')

# Fig.6: absolute risk, relative degradation, and realization effects.
sens=read('physical_sensitivity.json');digital=read('digital_realization.json')
names=['nominal','depth_0.8','depth_1.2','waist_0.8','waist_1.2']
labels=['Ref.',r'$0.8U_0$',r'$1.2U_0$',r'$0.8w$',r'$1.2w$']
f,(a,c)=plt.subplots(1,2,figsize=(6.5,2.55))
risks=[]
for i,(strategy,color) in enumerate([('nominal',N),('robust',R)]):
    rr=np.array([next(r['risk'] for r in sens if r['scenario']==name and r['strategy']==strategy) for name in names]);risks.append(rr)
    a.plot(np.arange(5)+(i-.5)*.16,rr,ls='',marker='o' if i==0 else 's',ms=4,
           mfc='white' if i==0 else color,mec=color,color=color,
           label='Nominal' if i==0 else 'Ensemble')
a.set_yscale('log');a.set_xticks(range(5),labels);a.set(ylabel='Mean infidelity',title='(a)');a.legend(fontsize=6.5,loc='upper left')
a.set_xlim(-.4,4.4)
for strategy,color in [('nominal',N),('robust',R)]:
    for resolution,ls in [(0.,'-'),(.01,'--')]:
        rr=sorted([r for r in digital if r['strategy']==strategy and r['quantization_over_waist']==resolution],key=lambda r:r['sample_period_tau'])
        c.semilogy([r['sample_period_tau'] for r in rr],[r['risk'] for r in rr],marker='o' if strategy=='nominal' else 's',ms=3,ls=ls,color=color,mfc='white' if strategy=='nominal' else color)
c.axhline(1e-4,color='#777777',ls=':',lw=.7)
c.set(xlabel=r'$\omega_0\Delta t_s$',ylabel='Mean infidelity',title='(b)')
c.legend(handles=[Line2D([],[],color='#444444',lw=1,label=r'$\Delta q/w=0$'),Line2D([],[],color='#444444',lw=1,ls='--',label=r'$\Delta q/w=0.01$')],fontsize=6.5,loc='upper left')
save(f,'main6_physical_scope')
print('Redesigned figures 1, 2 and 6 from archived records.')
import re
captions={
'fig:system':r'Decision architecture and actuator realization. (a) Schematic translation of a finite-depth Gaussian well at $L/w=1$; shaded shapes indicate localized states schematically, not calculated densities. (b) Hardware realization chain. (c) Command and actual trap center for the illustrative STA path at $b/\omega_0=2$. (d) Four-stage selection procedure for a fixed feasible library.',
'fig:budget':r'Resource-matched control construction and paired uncertainty. (a,b) Held-out mean infidelity versus equal total propagation allowance; colours identify control families, and solid/dashed curves denote nominal/ensemble training. (c,d) Ensemble-minus-nominal mean and empirical CVaR$_{.95}$ differences at 1200 sweeps. Open circles and filled squares denote $\omega_0T=8$ and 12. Bars are pointwise 95\% paired bootstrap intervals from 64 scenarios; a zero-crossing interval leaves the advantage unresolved. All 18 comparisons are exploratory without multiplicity correction; tail estimates do not guarantee rare-failure protection.',
'fig:scope':r'Scope of fixed-policy robustness. Blue open circles and orange filled squares denote nominal and ensemble controls in both panels. (a) Mean infidelity for independent depth and waist changes at fixed physical duration and distance; categorical points are not joined. Reducing the waist to $0.8w$ reverses the ranking, with ensemble risk about 65 times the nominal risk. (b) Sample-and-hold realization without quantization (solid) and with $\Delta q/w=0.01$ (dashed). The dotted line marks a $10^{-4}$ reference target. Connecting lines guide the eye between evaluated samples. These calculations do not supply statistical intervals or continuous guarantees.',
}
path=ROOT/'paper/manuscript.tex';text=path.read_text(encoding='utf-8')
for label,caption in captions.items():
    pattern=r'\\caption\{(?:(?!\\caption).)*?\}\\label\{'+re.escape(label)+r'\}'
    text,n=re.subn(pattern,lambda m:r'\caption{'+caption+r'}\label{'+label+'}',text,flags=re.S)
    assert n==1,(label,n)
path.write_text(text,encoding='utf-8')
# Extend existing self-contained captions without accumulating text on reruns.
path=ROOT/'paper/boundary_results.tex';text=path.read_text(encoding='utf-8')
for label,addition in [
    ('fig:criterion',' The inset in (b) resolves the two prospective crossing tasks on a local scale. Dotted guides in (d) mark the direct crossing and an illustrative $10^{-4}$ target; the shaded negative-gain half-plane in (a) has no positive-cost quadratic compensation mechanism.'),
    ('fig:bounds',' Shading in (b) illustrates the unclosed interval between the necessary lower bound and the achieved $10^{-2}$ duration; it is not a certified attainable region.')]:
    pattern=r'(\\caption\{(?:(?!\\caption).)*?)(\}\\label\{'+re.escape(label)+r'\})'
    text=re.sub(pattern,lambda m:m[1].replace(addition,'')+addition+m[2],text,flags=re.S)
path.write_text(text,encoding='utf-8')
