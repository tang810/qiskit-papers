# Novelty audit and claim boundary — 2026-10-29

## Audit outcome

The original broad novelty claim is rejected. Finite temperature, finite bandwidth, robust spring-constant transport, Gaussian optimal control and actuator predistortion have precedents. A search failure is not evidence of priority.

| Primary source | Direct overlap | What the present evidence actually adds |
|---|---|---|
| [Guéry-Odelin & Muga 2014](https://doi.org/10.1103/PhysRevA.90.063425) | Exact spectral response and frequency-robust transport | A specified inverse-actuator feasibility corridor under fixed command bounds, evaluated in the Gaussian model |
| [Pagano et al. 2024](https://doi.org/10.1103/PhysRevResearch.6.033282) | Thermal Gaussian optimization, bandwidth and laser noise | Frozen-setting crossovers, explicit lower/upper boundary distinctions and a documented independent archive audit |
| [Cicali et al. 2025](https://doi.org/10.1103/7r3w-8m61) | STA and optimization including transfer | Current single-well model omits pickup/release; no end-to-end superiority comparison is valid |
| [Wang et al. 2026 preprint](https://arxiv.org/abs/2610.25020) | Gaussian motion, position/depth basis optimization and uncertainty | Fixed executable-command constraints; independently checked conditional risk crossover. Joint depth control is outside the common fixed-depth adapter |
| [Trapped-ion shuttling study 2022](https://www.nature.com/articles/s41534-022-00579-3) | Filtering, predistortion and hardware limits | Confirms that actuator-aware transport itself cannot be presented as a new concept |

## Defensible research claims

1. Under the stated fixed model, hardware limits and selected controls, a Gaussian risk crossover is predicted quantitatively by a small-error curvature criterion and independently verified. Its numerical location is new output of this study; the Taylor principle is standard.
2. For the prescribed STA target, polynomial extrema determine an inverse-compensation feasibility boundary. The inverse filter is standard; no general optimum follows.
3. A probability-window bounded-force argument gives a necessary Gaussian fidelity-time bound without adding rest-to-rest mean-state assumptions. The derivation is provided; no first-in-literature claim is made.
4. The benchmark records counterexamples, numerical failures and unresolved author-data discrepancies. It does not establish universal optimizer dominance.

## Reproduction limits

[Zenodo archive](https://doi.org/10.5281/zenodo.12526758) downloaded and MD5 checked. The linked `qu_transport` source currently returns a login page; project API returns 404. Independent interpolated/held waveform replay does not exactly match the archived optimizer metrics. The user explicitly chose to finish publicly verifiable work without this source. This is an unresolved reproduction issue, not evidence of an error in the source paper.

The 2026 public STA reference was repropagated at the published parameters. Optimized coefficients were not inferred from plots. Common-setting Sinc and 17-variable adapters are labeled adaptations rather than author-code reproductions.

## Publication status

The computational contribution is now specific enough to review. Established novelty, priority, a tight global frontier and Q1 acceptance are not certified. Further literature review may subsume the proposed synthesis; the current manuscript must retain that distinction.
