"""Shared artwork settings informed by the locally downloaded QST papers."""
import matplotlib.pyplot as plt

def apply():
    plt.rcParams.update({
        'font.family':'sans-serif', 'font.sans-serif':['DejaVu Sans'],
        'mathtext.fontset':'dejavusans', 'font.size':8,
        'axes.labelsize':8, 'axes.titlesize':8,
        'axes.linewidth':0.65, 'axes.spines.top':False,
        'axes.spines.right':False, 'lines.linewidth':1.1,
        'lines.markersize':3.5, 'lines.markeredgewidth':0.6,
        'xtick.labelsize':7, 'ytick.labelsize':7,
        'xtick.direction':'in', 'ytick.direction':'in',
        'xtick.major.width':0.6, 'ytick.major.width':0.6,
        'legend.fontsize':7, 'legend.frameon':False,
        'legend.handlelength':1.8, 'legend.columnspacing':1.2,
        'savefig.dpi':600, 'svg.fonttype':'none',
    })

def panel_labels(figure):
    """Move panel IDs out of prose headings, following Sokol et al. Fig. 2."""
    import re
    for ax in figure.axes:
        for loc in ['left','center','right']:
            title=ax.get_title(loc=loc)
            match=re.match(r'^\(([a-z])\)',title)
            if match:
                ax.set_title('',loc=loc)
                ax.text(-.12,1.035,'('+match[1]+')',transform=ax.transAxes,
                        fontsize=8,fontweight='bold',va='bottom',ha='left')
                break
