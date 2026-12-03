# Research questions and falsification criteria

RQ1: Does optimizing the executable command rather than the ideal trap trajectory improve Gaussian final fidelity under a specified low-pass response? Compare MJ, endpoint-smooth STA, nominal optimization and robust optimization with identical command constraints and evaluation time. Any violated constraint excludes the candidate. Failure to outperform is a valid negative result.

RQ2: Do actuator distortion, frequency uncertainty and nonharmonicity produce reproducible, interpretable strategy crossings? Any crossing must survive fixed-control spatial/time/domain refinement and multiple optimization starts. A crossing of one pair of arbitrary waveforms alone is not a sufficient paper contribution.

RQ3: Can an approximate spectral-response criterion predict the crossings in the Gaussian regime? Compare with a simpler method that just precompensates the known actuator. If generic inverse filtering explains all gains, the proposed contribution is weak.

RQ4: Which lower bounds apply to classical centers or mean trajectories, and which numerical times are only achieved upper bounds? Local optimization failure cannot certify impossibility. A grid's earliest successful sample is not the global Tmin.

Mandatory novelty comparisons: PRA2014 robust Fourier protocols; PRR2024 thermal optimal transport; PRApplied2025 transfer and STA; Wang2026 Gaussian robust GRAPE. Current status: candidate questions, not validated novel findings.

Prerequisites still incomplete: final Science supplementary reconciliation; thermal ensemble/continuum and severe-loss convergence; Gaussian-optimized independent benchmark; fixed physical actuator slew limits. Do not pass checklist gate A solely because the small ground-state validation suite passes.
