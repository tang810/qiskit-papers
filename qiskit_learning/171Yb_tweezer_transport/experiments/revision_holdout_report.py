"""Tabulate prospective results without changing any frozen predictions."""
from revision_core import *
from hashlib import sha256
pred=json.loads((REV/'holdout_predictions.json').read_text());valid=json.loads((REV/'holdout_validation.json').read_text())
assert len(pred)==len(valid)==3
digest=sha256((REV/'holdout_predictions.json').read_bytes()).hexdigest()
main=[];full=[];summary=[]
for p in pred:
    v=next(v for v in valid if all(v[k]==p[k] for k in ['scale','T','bw']))
    assert v['prediction_file_sha256']==digest
    root=(v['refinement']['root'] if v['refinement'] else v['direct_roots'][0]) if v['direct_roots'] else None
    name=f"({p['scale']:g}, {p['T']:g}, {p['bw']:g})"
    if p['predicted_root']:
        lo,hi=p['prospective_search_bracket'];forecast=f"{100*p['predicted_root']:.4f} [{100*lo:.3f}, {100*hi:.3f}]"
    else:forecast='No local crossing'
    error=abs(p['predicted_root']-root)/root if root and p['predicted_root'] else None
    shift=v['refinement']['relative_shift'] if v['refinement'] else None
    direct=f'{100*root:.4f}' if root else 'None sampled'
    err=f'{100*error:.3f}\\%' if error is not None else '--'
    sh=f'{100*shift:.3f}\\%' if shift is not None else '--'
    main.append(f'{name} & {forecast} & {direct} & {err} & {sh} '+r'\\')
    for c in v['curve']:
        full.append(f"{p['scale']:g} & {p['T']:g} & {p['bw']:g} & {p['delta0']:.5g} & {p['estimates'][1]['delta2']:.5g} & {100*c['sigma']:g} & {c['risks'][1]-c['risks'][0]:.5g} "+r'\\')
    curv=[(a[3]+a[4]-2*a[0])/.004**2 for a in p['local_errors']]
    prefix=0.;passed=True;residuals=[]
    for c in v['curve']:
        approximations=[p['local_errors'][j][0]+c['sigma']**2*curv[j]/6 for j in range(2)]
        residual=[abs(approximations[j]-c['risks'][j]) for j in range(2)]
        ok=all(residual[j]<=max(1e-7,.1*c['risks'][j]) for j in range(2))
        residuals.append(dict(sigma=c['sigma'],absolute_residual=residual,individual_risk_valid=ok))
        passed=passed and ok
        if passed:prefix=c['sigma']
    summary.append(dict(task=name,prediction=p['predicted_root'],direct_root=root,relative_prediction_error=error,
                        bracket_hit=v['root_in_prospective_bracket'],refined_shift=shift,
                        sampled_validity_prefix=prefix,quadratic_residuals=residuals))
table=ROOT/'paper/revision_tables'
for name,rows in [('holdout_main.tex',main),('holdout_full.tex',full)]:
    (table/name).write_text('\n'.join(rows)+'\n'+r'\bottomrule'+'\n',encoding='utf-8')
paired=json.loads((REV/'round2_paired_comparisons.json').read_text())
focused=[]
for r in paired:
    if ' R - N' not in r['comparison']:continue
    def cell(k):
        a=r[k];return f"{a['difference']:.3g} [{a['ci95'][0]:.3g}, {a['ci95'][1]:.3g}]"
    focused.append(f"{r['T']:g} & {r['comparison'].split()[0]} & {cell('mean')} & {cell('empirical_cvar95')} "+r'\\')
(table/'paired_focused.tex').write_text('\n'.join(focused)+'\n'+r'\bottomrule'+'\n',encoding='utf-8')
write('holdout_summary.json',summary)
print(json.dumps(summary,indent=2))
