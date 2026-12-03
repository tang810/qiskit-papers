"""Distinguish retrospective diagnostics, prospective forecasts and solver checks."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[1]

for name in ['manuscript.tex', 'boundary_results.tex', 'supplement.tex']:
    p = ROOT/'paper'/name
    s = p.read_text(encoding='utf-8')
    detail = 'This evaluation is separate from the local quadratic prediction and uses the same Gaussian propagator with increased spatial, temporal and quadrature resolution; it is not a reproduction with an independently implemented solver.'
    s = s.replace(detail+' ', '')
    replacements = {
        'a higher-order sign-margin test': 'an empirical higher-order sign-margin check',
        'A measured higher-order sign margin, direct Gaussian risks and an absolute error target delimit where that choice is justified.':
        'An a posteriori numerical validity diagnostic compares the quadratic approximation with full Gaussian risks; the three prospectively frozen new-task forecasts provide the out-of-original-grid prediction evidence. An absolute error target separately determines practical utility.',
        'It is an empirical sign check, not a derivative-bound certificate or an interpolation guarantee.':
        'This empirical higher-order sign-margin check is an a posteriori numerical validity diagnostic: its residuals require the full Gaussian risks at the same sampled point. Thus the dots do not constitute independent a priori predictions, a derivative-bound certificate or an interpolation guarantee. The three frozen new-task forecasts below provide the separate prospective evidence.',
        'Dots identify sampled preferences resolved by the quadratic sign-margin check and individual-risk validity test; undotted colors rely on direct Gaussian risks.':
        'Dots identify sampled preferences passing an a posteriori numerical validity diagnostic based on full-risk residuals and the individual-risk tolerance; they are not a priori predictions. Undotted colors rely on direct Gaussian risks.',
        'New-task forecasts and independent full-Gaussian validation.':
        'New-task forecasts and separate full-Gaussian risk evaluation with numerical refinement.',
        'Brackets were frozen before validation.':
        'Brackets were frozen before risk evaluation, which uses the same Gaussian propagation framework, rather than an independently implemented solver.',
        'Full Gaussian validation uses 11-node uniform-risk quadrature':
        'Separate full-Gaussian risk evaluation uses 11-node uniform-risk quadrature',
        'The SM records local coefficients and actual validation risk differences.':
        'This evaluation is separate from the local quadratic prediction and uses the same Gaussian propagator with increased spatial, temporal and quadrature resolution; it is not a reproduction with an independently implemented solver. The SM records local coefficients and actual validation risk differences.',
        'while independent refinement shifts the roots': 'while numerical refinement shifts the roots',
        'independent refinement gives critical halfwidths': 'numerical refinement gives critical halfwidths',
        'are independently checked with finer dynamics and higher quadrature order': 'are checked using finer dynamics and higher quadrature order within the same propagation framework',
        'the independently refined Gaussian root': 'the numerically refined Gaussian root',
        'New region boundaries receive six independent refinement checks': 'New region boundaries receive six numerical refinement checks using the same Gaussian propagation framework',
        'Six roots are independently recomputed': 'Six roots are recomputed within the same Gaussian propagation framework',
        'It does not provide an independent prediction outside the verified sample points.':
        'It is an a posteriori numerical validity diagnostic, not an a priori prediction at those points or outside the verified sample.',
    }
    for old, new in replacements.items():
        s = s.replace(old, new)
    if name == 'manuscript.tex':
        anchor = 'The curvature trends in Fig.'
        paragraph = r'''The coefficient signs distinguish three physical situations. For $\Delta_2<0$, ensemble training has not reduced the curvature associated with the studied static depth error: robustness to the combined training errors need not imply robustness to this particular uncertainty. For $\Delta_0>0$ and $\Delta_2>0$, the waveform sacrifices nominal accuracy but gains reduced depth sensitivity; increasing uncertainty can offset that cost and reverse the policy ranking within the small-error regime. When higher-order terms become appreciable, this balance no longer locates a reliable threshold, so policy choice must return to full Gaussian quantum dynamics. The observed short-duration negative gains, positive-gain crossings and large-error failures respectively support these three situations for the fixed feasible library.'''
        if paragraph not in s:
            s = s.replace(anchor, paragraph+'\n\n'+anchor, 1)
    if name == 'boundary_results.tex':
        s = re.sub(r'(Hatching marks cells where both mean errors exceed 0\.01\.).*?(?=\}\\label\{fig:regions\})',
                   lambda m: m.group(1)+' Dots identify sampled preferences passing an a posteriori numerical validity diagnostic based on full-risk residuals and the individual-risk tolerance; they are not a priori predictions. Undotted colors rely on direct Gaussian risks.', s, flags=re.S)
        s = s.replace('The criterion accurately predicts the small-error crossings for several geometries.',
                      'Retrospective comparison shows agreement between the criterion and small-error crossings for several original-grid geometries.')
        old = 'Prefix membership alone does not certify a root.'
        new = 'Positive gain can offset a nominal penalty; negative gain provides no such small-error mechanism. Filled-symbol validity is diagnosed a posteriori; prefix membership alone does not certify a root.'
        s = s.replace(old, new) if new not in s else s
    if name == 'supplement.tex':
        anchor = '\\subsection{Prospective new-task validation}\n'
        clarification = 'The full-risk check is separate from the frozen local approximation but uses the same Gaussian propagation framework with numerical refinement; it is not a reproduction by an independently implemented solver.\n'
        if clarification not in s:
            s = s.replace(anchor, anchor+clarification)
    p.write_text(s, encoding='utf-8')
print('Prediction scope, a posteriori diagnostics and coefficient-sign interpretation clarified.')
