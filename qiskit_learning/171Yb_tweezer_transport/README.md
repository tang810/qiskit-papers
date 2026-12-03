## Current local freeze: v1.0.3-review (2026-11-04)

Operational selection table and source-specific parameter provenance are included. Manifest bytes and complete registered file hashes are checked before and after extracted-package verification. No public deposition or author metadata is implied. See REPRODUCIBILITY.md and TENTH_REVIEW_RESPONSE.md.

## 当前整理版本 v1.0.0-review（2026-11-02）

见 [FIFTH_REVIEW_RESPONSE.md](FIFTH_REVIEW_RESPONSE.md) 和 [REPRODUCIBILITY.md](REPRODUCIBILITY.md)。文献18条；正式补充材料移除7张历史图；关键词及图件已整理；使用无期刊名称的普通页码。作者与声明按用户要求暂缓；版本尚未公开存储，没有公共URL或DOI。
## QST格式与计算价值检查（2026-11-02）

当前逐项回应见 [FOURTH_REVIEW_RESPONSE.md](FOURTH_REVIEW_RESPONSE.md)。用户已确认使用QST模板，现用官方iopjournal类；固定波形后的计算成本和性能目标收益已补入正文。作者身份信息继续待补。无PDF输出的两遍排版日志检查：超宽与引用错误均为0。
## 独立预测验证及生成修复（2026-11-02）

当前逐项回应见 [THIRD_REVIEW_RESPONSE.md](THIRD_REVIEW_RESPONSE.md)。修复文本生成的累积重复并加入字节级幂等回归测试；新增3组网格外任务，先冻结局部判据预测再作完整高斯验证。正文统计聚焦均值，CVaR为辅助；共11项测试通过。预测与验证记录在results/major_revision/holdout_*.json中。
## 第二轮审查修改（2026-11-02）

当前内容与逐项回应见 [SECOND_REVIEW_RESPONSE.md](SECOND_REVIEW_RESPONSE.md)。新增18项配对比较、32组曲率诊断及更新后的Fig.3–4；未新增动力学仿真。当前复现入口已包含第二轮处理步骤。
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





