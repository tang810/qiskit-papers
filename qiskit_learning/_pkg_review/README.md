## 2026-11-02 major revision — current entry point

Read [MAJOR_REVISION_RESPONSE.md](MAJOR_REVISION_RESPONSE.md) for the scientific changes and review response. The current manuscript has six main figures; results and protocol are in results/major_revision, with pointwise tables in paper/revision_tables.

Run `python experiments/reproduce_major_revision.py --check-only` to check the archived results and tests. Run without that flag to resume the numerical pipeline; `--fresh` archives this revision's outputs before recomputation. Frozen baseline inputs remain explicit dependencies. The historical entry points below preserve earlier studies and can regenerate older manuscript versions; use the major-revision entry point for the current paper. Author information and a journal-specific template are deferred at the user's request.
# 171Yb tweezer transport — reproducible research pilot

## Extension completed on 2026-10-29

The current primary entry point is [BOUNDARY_STUDY_REPORT.md](BOUNDARY_STUDY_REPORT.md), with derivations in docs/transition_and_boundary_derivations.md and claim review in docs/novelty_audit_v2.md. The open manuscript.tex has been updated in place and includes paper/boundary_results.tex. Five new figures, fixed-hardware envelopes, conditional Gaussian risk crossovers and public-data comparisons are stored in results/boundary_study/.

To reproduce the extension, use `python experiments/reproduce_boundary_study.py`. It checks/downloads the 23.6 MB public author archive if absent and never executes downloaded author code. Frozen crossover waveforms are in configs/frozen_switch_controls.json; they are held fixed under later optimizer changes. Author-code replay remains unresolved because the source repository requires login. Necessary bounds and achieved upper bounds are separate; the interval between them is not a global optimum certificate.

The remaining text records the original pilot and its historical scope.

Start with [EXECUTION_REPORT.md](EXECUTION_REPORT.md) (Chinese). This repository implements a real, run numerical pilot following the supplied checklist. **It does not claim the checklist's scientific completion or a submission-ready Q1 paper.** No experimental device has been controlled.

## Reproduction

Python 3.12.10, NumPy 2.5.3, SciPy 1.18.1 were used. Install requirements in an isolated environment, then run from this directory:

```powershell
python experiments/reproduce.py
```

This executes tests, reference checks, actual Gaussian dynamics, optimization, independent holdout diagnostics and report/figure generation. Outputs are overwritten inside this dedicated project only. The Gaussian studies require more time than unit tests. To inspect existing results without rerunning optimization, run `python experiments/report.py`.

Actual runtime environment in the shared workspace: `../.venv/Scripts/python.exe`. Version fingerprints and seeds are in results/raw/manifest.json. YAML files describe assumptions; the current executable scenario is centralized in experiments/pilot.py:parameters(). Configurable YAML-driven experiment loading is pending; editing YAML alone does not change simulations.

## Evidence and limitations

- docs/: traceable references, model, derivations, novelty questions and literature matrix.
- configs/: parameter provenance and explicitly assumed uncertainty ranges.
- controls/, hardware/, solver/, optimization/: functioning computational implementations.
- validation/: analytic, independent-integrator, grid/domain/thermal and rejected-run evidence.
- results/raw/: fixed waveforms, all optimization logs, test scenarios and outcomes.
- results/figures/: six diagnostic figures as PNG and SVG. Figure 4 is not a final Gaussian phase diagram; Figure 5 is not a globally optimized frontier.
- paper/: English preliminary manuscript and supplementary methods. main.tex includes manuscript.tex.

The intended Science reference is Li et al., DOI 10.1126/science.adz9952, confirmed by the user. Author-preprint appendices were consulted; final supplementary-version agreement remains unresolved. The assumed 0.7 um local displacement differs from the approximately 300 um galvo move in that experiment. Most pilot bound populations are unity; observed excitation improvements cannot be advertised as improved survival or internal-state coherence.

The top scientific tasks remain a genuinely differentiated crossover/bound result and fair recent-literature comparisons. All four original decision gates remain unpassed as whole gates. The task ledger records partial completion rather than ticking unfinished scientific claims.

