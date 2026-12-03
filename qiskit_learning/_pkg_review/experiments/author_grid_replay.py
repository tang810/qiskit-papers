"""Resolve archived pulse sampling convention, without changing authors' waveform."""
from boundary_core import *
import zipfile,io
from scipy.constants import k as kb,hbar
from scipy.linalg import svdvals
z=zipfile.ZipFile(OUT/'literature/Pagano2024_data_transport.zip')
rows=[]
for total in [19.,25.,31.]:
    pref='distance_3um_data/results_mode_3_d_3.0/quadratic_oc_pulse_beta_7.6382/'
    raw=np.loadtxt(io.BytesIO(z.read(pref+f'best_pulse_t_{total:.1f}_Sinc_avg_0.dta')),delimiter=',')
    table=np.loadtxt(io.BytesIO(z.read(pref+'best_fom_time_Sinc.txt')))
    expected=float(table[table[:,0]==total,1][0])
    for mass in [1.46e-25,88*1.66053906660e-27]:
        U=kb*.001;w=.5e-6;om=np.sqrt(4*U/(mass*w*w));a=np.sqrt(hbar/(mass*om));D=U/(hbar*om);W=w/a;L=3e-6/a
        x,k=grid(L,4096,35);e,u=spectrum(x,k,D,W,count=8);target=translate(u,k,L)
        weights=np.exp(-(e-e[0])*hbar*om/(kb*1e-6));weights/=weights.sum()
        for subdivision in [1,4]:
            # Treat archived values as held AWG words, as opposed to continuous linear interpolation.
            q=np.repeat((raw[:,2]-raw[0,2])*1e-6/a,subdivision);dt=total*1e-6*om/len(q)
            psi=u.copy();kin=np.exp(-.5j*k*k*dt)[:,None];hold=[]
            for j,center in enumerate(q):
                phase=np.exp(.5j*dt*D*np.exp(-2*((x-center)/W)**2))[:,None]
                psi=phase*ifft(kin*fft(phase*psi,axis=0),axis=0)
                if j/len(q)*total>total-10 and j%subdivision==0:
                    M=np.sqrt(weights)[:,None]*(target.conj().T@psi)*np.sqrt(weights)[None,:]
                    hold.append(1-float(svdvals(M).sum()**2))
            r=dict(total_time_us=total,mass_kg=mass,subdivision=subdivision,expected_error=expected,error=float(np.mean(hold)),
                    convention='Each archived pulse entry held for total_time/number_entries; 10us hold average')
            rows.append(r);save('author_grid_replay.json',rows);print(json.dumps(r),flush=True)
