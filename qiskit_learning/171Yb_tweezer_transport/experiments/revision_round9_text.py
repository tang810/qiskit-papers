"""Clarify distribution conventions and give an archived-data selection example."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'paper/boundary_results.tex';s=p.read_text(encoding='utf-8')
moment=r'''For a zero-mean symmetric error distribution, the quadratic term is $\mu_2r_i''(0)/2$, where $\mu_2=\mathbb E[\delta^2]$; hence the leading crossover satisfies $\mu_{2,c}=2\Delta_0/\Delta_2$. We report the uniform halfwidth $\sigma$, for which $\mu_2=\sigma^2/3$, giving the factor 6 in Eq.~\eqref{eq:critical}. If the error scale is instead its standard deviation $s$, the threshold is $s_c^2=2\Delta_0/\Delta_2$ for any such distribution, including a Gaussian; distributions with the same variance have the same quadratic prediction. The fourth central moment controls the next-order contribution and remainder, not this quadratic prefactor. Extension beyond bounded uniform errors requires a remainder controlled over the chosen distribution's support.'''
anchor='At smaller uncertainty the nominal penalty dominates;'
if moment not in s:s=s.replace(anchor,moment+'\n\n'+anchor,1)
intuition='A longer excursion at fixed duration raises the required command speed and acceleration while their limits remain fixed, leaving less room for waveform corrections; this provides a physical reason for the short-time, long-distance searches to be difficult. It is not a measured saturation count or a proof that these four tasks violate a necessary feasibility bound.'
anchor='Those cells mean that the search did not supply a pair, not that the physical task is impossible.'
if intuition not in s:s=s.replace(anchor,anchor+' '+intuition,1)
p.write_text(s,encoding='utf-8')

p=ROOT/'paper/manuscript.tex';s=p.read_text(encoding='utf-8')
s=s.replace('The reviewed v1 reports','Wang et al. v1 reports')
s=s.replace('correctly identify two local crossings','identify two local crossings')
bridge='The crossover criterion presumes a chosen candidate pair; the equal-budget comparison asks the prior practical question of whether ensemble training is worth its computational cost under the declared search allowance.'
anchor='We count one forward or one adjoint time-evolution sweep'
if bridge not in s:s=s.replace(anchor,bridge+'\n\n'+anchor,1)
example=r'''As a worked example, take $(L/w,\mathcal T,\beta)=(1,12,2)$ with uniform depth halfwidth $\sigma=0.02$. First, retain the two archived waveforms only after checking their commands against the fixed hardware limits. Second, their $\Delta_0\simeq6.76\times10^{-5}$ and $\Delta_2\simeq3.00$ predict a crossover near 1.163\%, suggesting the ensemble policy at 2\%. Third, separate full-Gaussian quadrature gives mean errors $2.11\times10^{-4}$ (nominal) and $7.88\times10^{-5}$ (ensemble); the residual-based validity diagnostic passes at this sampled halfwidth. For a finite-sample statistical comparison, evaluate this same pair on paired samples from the same declared uncertainty distribution and compute its mean-difference interval; intervals from the separate combined-error benchmark cannot be transferred to this depth-only example. Fourth, the directly evaluated ensemble risk meets a mean-infidelity target of $10^{-4}$ whereas the nominal risk does not. Thus the archived example implements deterministic risk selection and the absolute-target check, while making explicit the additional matched sampling required for a statistical claim.'''
anchor=r'\section{Discussion and conclusion}'
if example not in s:s=s.replace(anchor,r'\subsection{Worked selection example}'+'\n'+example+'\n\n'+anchor,1)
p.write_text(s,encoding='utf-8')

p=ROOT/'paper/supplement.tex';s=p.read_text(encoding='utf-8')
detail=r'''More generally, a zero-mean symmetric distribution with central moments $\mu_2$ and $\mu_4$ gives $R_i=r_i(0)+\mu_2r_i''(0)/2+\rho_i$ with $|\rho_i|\le M_i\mu_4/24$, provided the fourth-derivative bound holds on the support. Thus the quadratic crossover is $\mu_{2,c}=2\Delta_0/\Delta_2$. For the uniform halfwidth convention, $\mu_2=\sigma^2/3$ and $\mu_4=\sigma^4/5$; for a centered Gaussian with standard deviation $s$, $\mu_2=s^2$ and $\mu_4=3s^4$. At equal variance the quadratic predictions agree, but the fourth-order terms can differ. Applying the bound on unbounded support would require global control of the remainder; no Gaussian-error validation is claimed here.'''
anchor='Second derivatives use centered steps'
if detail not in s:s=s.replace(anchor,detail+'\n\n'+anchor,1)
p.write_text(s,encoding='utf-8')
print('Moment dependence, constraint intuition and worked selection example applied.')
