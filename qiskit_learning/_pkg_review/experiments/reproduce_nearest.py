"""Independent published-setting repropagation of openly archived author waveforms.

The downloaded scripts are inspected as data, never executed.
"""
from boundary_core import *
import zipfile,io
from scipy.constants import k as kb,hbar
from scipy.linalg import svdvals

folder=OUT/'literature';z=zipfile.ZipFile(folder/'Pagano2024_data_transport.zip')
evidence=[]
# Figure-of-merit tables and author-provided pulses; unmodified numerical fields retained.
for beta in ['7.6382','0.7638','0.2546']:
    for mode in [1,3]:
        suffix='quadratic_oc_pulse' if mode==3 else 'quadratic_pulse'
        prefix=f'distance_3um_data/results_mode_{mode}_d_3.0/{suffix}_beta_{beta}/'
        data=np.loadtxt(io.BytesIO(z.read(prefix+('best_fom_time_Sinc.txt' if mode==3 else 'best_fom_time.txt'))))
        for row in data:evidence.append(dict(beta=beta,mode=mode,total_time_us=float(row[0]),transport_time_us=float(row[0]-10),author_error=float(row[1])))
save('literature/author_fom_tables.json',evidence)

mass=1.46e-25;U=kb*.001;w=.5e-6;omega=np.sqrt(4*U/(mass*w*w));a=np.sqrt(hbar/(mass*omega));D=U/(hbar*omega);W=w/a;L=3e-6/a
def repro(total,mode,n,dt_us):
    # Authors' time series stores trap depth (mK), position (um), waist/2 (um).
    pref='distance_3um_data/results_mode_3_d_3.0/quadratic_oc_pulse_beta_7.6382/'
    path=pref+f'best_pulse_t_{total:.1f}_Sinc_avg_0.dta'
    archived=np.loadtxt(io.BytesIO(z.read(path)),delimiter=',')
    steps=int(np.ceil(total/dt_us));tt=np.linspace(0,total,steps+1);dt=total*1e-6*omega/steps
    if mode==3:q=(np.interp((tt[:-1]+tt[1:])/2,archived[:,0],archived[:,2])-archived[0,2])*1e-6/a
    else:
        tp=total-10;s=np.clip((tt[:-1]+tt[1:])/2/tp,0,1)
        q=L*np.where(s<=.5,2*s*s,1-2*(1-s)**2)
    x,k=grid(L,n,margin=35);e,u=spectrum(x,k,D,W,count=8);target=translate(u,k,L)
    weights=np.exp(-(e-e[0])*hbar*omega/(kb*1e-6));weights/=weights.sum()
    psi=u.copy();kin=np.exp(-.5j*k*k*dt)[:,None];hold=[]
    for j,center in enumerate(q):
        phase=np.exp(.5j*dt*D*np.exp(-2*((x-center)/W)**2))[:,None]
        psi=phase*ifft(kin*fft(phase*psi,axis=0),axis=0)
        if tt[j+1]>=total-10 and j%max(1,steps//200)==0:
            overlap=(np.sqrt(weights)[:,None]*(target.conj().T@psi))*np.sqrt(weights)[None,:]
            hold.append(1-float(svdvals(overlap).sum()**2))
    author=next(r['author_error'] for r in evidence if r['beta']=='7.6382' and r['mode']==mode and r['total_time_us']==total)
    return dict(source='doi:10.5281/zenodo.12526758',archived_pulse=path if mode==3 else 'analytic published Eq.5',
                total_time_us=total,transport_time_us=total-10,mode=mode,n=n,dt_us=total/steps,
                reproduced_error=float(np.mean(hold)),author_error=author,absolute_difference=abs(float(np.mean(hold))-author),
                mass_kg=mass,depth_J=U,waist_m=w,temperature_K=1e-6,metric='time-average mixed-state Uhlmann infidelity over 10us hold',
                note='Independent interpolated author waveform; not rerunning author optimizer',norm_error=float(np.max(abs(np.sum(abs(psi)**2,axis=0)-1))))

path=OUT/'literature_repropagation.json';rows=json.loads(path.read_text()) if path.exists() else []
for total in [19.,25.,31.]:
    for mode in [1,3]:
        for n,dt_us in [(2048,.05),(4096,.025)]:
            if any(r['total_time_us']==total and r['mode']==mode and r['n']==n for r in rows):continue
            r=repro(total,mode,n,dt_us);rows.append(r);save('literature_repropagation.json',rows)
            print(f'Pagano total={total} mode={mode} n={n}: reproduced={r["reproduced_error"]:.6g}, archived={r["author_error"]:.6g}',flush=True)
