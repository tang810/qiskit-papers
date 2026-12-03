"""Publication artwork and figure-size audit; no new quantum simulation."""
from revision_core import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from matplotlib.text import Text
FIG=ROOT/'results/figures'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.titlesize':8,'axes.labelsize':8,
                     'axes.spines.top':False,'axes.spines.right':False})
from artwork_style import apply
apply()
f,ax=plt.subplots(1,2,figsize=(6,2.8),gridspec_kw={'width_ratios':[1.1,1]})
ax[0].axis('off')
ax[0].set_title('(a)',loc='left')
for y,label in [(.85,'Candidate controls\nendpoint and hardware limits'),(.60,'Realized trap\ndelay / held words / actuator'),(.35,'Finite-depth Gaussian\nrisk evaluation'),(.10,'Policy selection\nrisk and target threshold')]:
    ax[0].text(.5,y,label,ha='center',va='center',fontsize=8,
               bbox=dict(boxstyle='round',fc='#e9f1fa',ec='#274c77'),transform=ax[0].transAxes)
for y in [.70,.45,.20]:ax[0].annotate('',xy=(.5,y-.03),xytext=(.5,y+.04),arrowprops=dict(arrowstyle='->'),xycoords='axes fraction')
t=np.linspace(0,12,2401);q=polys(12,LREF,'sta')[0](t/12);actual=execute(t,q,2)
ax[1].plot(t,q/LREF,label='Command');ax[1].plot((t[:-1]+t[1:])/2,actual/LREF,'--',label='Actual trap')
ax[1].set(xlabel=r'$\omega_0t$',ylabel=r'Position / $L$');ax[1].set_title(r'(b) $b/\omega_0=2$',loc='left');ax[1].legend(fontsize=7)
f.tight_layout()
for extension in ['png','svg','eps']:f.savefig(FIG/('fig1.'+extension),dpi=600,bbox_inches='tight')
plt.close(f)
import runpy
runpy.run_path(str(ROOT/'experiments/revision_round13_artwork.py'),run_name='__main__')
names=['fig1','main2_budget','main3_gaussian_regions','main4_criterion','main5_feasibility','main6_physical_scope',
       'supp_retuning_starts','supp_thermal_convergence']
rows=[]
for name in names:
    im=Image.open(FIG/(name+'.png'));dpi=im.info.get('dpi',(600,600))
    width_inches=im.width/dpi[0];scale=(153/25.4)/width_inches
    eps=(FIG/(name+'.eps')).read_text(errors='replace')
    rows.append(dict(figure=name,pixels=list(im.size),nominal_dpi=list(dpi),
                     effective_dpi_at_153mm=im.width/(153/25.4),
                     nominal_width_inches=width_inches,scale_to_153mm=scale,
                     conservative_min_font_pt=7*scale,vector_eps=bool(eps.startswith('%!PS'))))
write('submission_artwork_audit.json',rows)
print(json.dumps(rows,indent=2))
