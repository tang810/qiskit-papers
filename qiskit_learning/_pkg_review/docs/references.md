# Reference audit — accessed 2026-10-28

1. Chen et al., *Optimal trajectories for efficient atomic transport without final excitation*, PRA 84, 043415 (2011). https://doi.org/10.1103/PhysRevA.84.043415 . Invariant-based inverse engineering with bounded displacement and optimality criteria; foundational, not a novelty claim here.
2. Guéry-Odelin and Muga, *Transport in a harmonic trap: Shortcuts to adiabaticity and robust protocols*, PRA 90, 063425 (2014). https://doi.org/10.1103/PhysRevA.90.063425 . Exact acceleration-Fourier response and robustness to spring-constant errors.
3. Pagano et al., *Optimal control transport of neutral atoms in optical tweezers at finite temperature*, PR Research 6, 033282 (2024). https://doi.org/10.1103/PhysRevResearch.6.033282 ; https://arxiv.org/abs/2402.17831 . Gaussian confinement, finite temperature, laser noise, optimized transport. Direct nearest neighbor; full benchmark reproduction pending.
4. Hwang et al., *Fast and reliable atom transport by optical tweezers* (2025 publication; 2024 preprint). https://arxiv.org/abs/2410.22627 . Experimental STA transport, including long-distance protocols. Exact publication metadata and supplementary review pending.
5. Cicali et al., *Fast neutral-atom transport and transfer between optical tweezers*, PR Applied 24, 024070 (2025). https://doi.org/10.1103/7r3w-8m61 . Static/moving Gaussian traps, transfer, STA and optimal pulse shaping. Our single-trap model does not reproduce the pickup/dropoff stages.
6. Wang et al., *Fast and High-Fidelity Motional-State-Preserving Transport in Optical Tweezers*, arXiv:2610.25020v1 (2026-10-18, preprint). https://arxiv.org/abs/2610.25020 . Direct overlap: Gaussian dynamics, STA-seeded position/depth optimization, thermal populations and depth noise. Smooth basis does not itself enforce hard actuator response constraints (Sec. II.2). This candidate distinction needs full literature audit; not proof of novelty.
7. Li et al., *Fast, continuous, and coherent atom reloading in a neutral-atom qubit array*, Science 393, 1213–1216 (2026), DOI https://doi.org/10.1126/science.adz9952 . User confirmed intended paper. Available author preprint with appendices: https://arxiv.org/html/2506.15633v1 . Preprint title uses “replacement”; version differences from final supplementary material remain unverified.
8. NIST, isotopic compositions of Yb: https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=Yb . Mass used from this identified table, not represented as latest mass evaluation.

## Science parameter extraction (author preprint, not final supplementary calibration)

Figure 2h reports U0/h=1.94 MHz and 4.5 um tweezer spacing. Section II describes 488 nm crossed-AOD array generation and a galvo moving the loaded array approximately 300 um. Section I states 1 ms transport; Section III gives 10 uK after cooling. These belong to different stages, not one complete calibrated operating point. No trap waist or measured galvo transfer function has been extracted. We therefore assume 0.7 um waist and study local L/w=1 transport as a pilot. No claim to reproduce the 300 um experimental protocol.

The local file `论文/周天伟-science.pdf` and Downloads/science.add1969.pdf are the 2023 Hall-response paper on 173Yb, unrelated to the intended 171Yb hardware reference. They are excluded from parameter calibration.

## Novelty and journal status

Changing atom species, adding static depth errors, or replacing an optimizer does not establish novelty. Candidate contribution: an explicitly modeled actuator command feasible set and performance boundaries that persist in Gaussian dynamics and independent validation. This has NOT yet passed novelty or publishability gates. No JCR category/year or Q1 classification has been verified, and no journal suitability claim is made.
