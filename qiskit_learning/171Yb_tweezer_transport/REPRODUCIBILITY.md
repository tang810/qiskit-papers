# Reproducibility release v1.0.3-review

Status: local, unpublished review release. No public repository, permanent URL or DOI exists for this release. Authorship, funding, competing interests, contribution declarations and license selection await the author. No license or identity has been inferred. This document is not a declaration that public deposition has occurred.

The supplied archive contains the complete local source tree needed by the current revision, including frozen controls and baseline numerical inputs. Files are indexed with SHA256 hashes in RELEASE_MANIFEST.json. The data version is v1.0.3-review; the original 36-task map and its 32 feasible policy pairs remain separate from the three prospectively selected tasks. Timing records are workstation measurements, not universal performance guarantees.

## Environment

Tested with CPython 3.12.10, NumPy 2.5.3, SciPy 1.18.1, Matplotlib 3.11.2 and PyYAML 6.0.3. Exact plotting dependencies are in requirements-lock.txt. Qiskit is not used by this transport project. Run from the extracted project root:

```text
python -m venv .venv
# Activate this environment using the command appropriate to your operating system.
python -m pip install -r requirements-lock.txt
python experiments/reproduce_major_revision.py --check-only
```

The check command first verifies RELEASE_MANIFEST.sha256 against the exact bytes of RELEASE_MANIFEST.json, then checks every registered file SHA-256 and the complete eligible file inventory. Missing, modified or unregistered eligible files cause failure before tests. It then runs solver/resource and manuscript-generation tests and the recorded-result audit in a disposable copy, without rewriting the frozen source record. A small solver test is included; the full study is not rerun.

Standalone integrity verification:

```text
python experiments/release_integrity.py
```

RELEASE_MANIFEST.sha256 is an external checksum for the manifest, excluded from the manifest itself to avoid a circular hash. The ZIP has an adjacent .zip.sha256 checksum. These checks detect accidental corruption and version drift; they are not cryptographic signatures. Release contents include paper sources/class, current and historical numerical data, frozen controls/configurations, code/tests, figures and plotting scripts, environment locks and documentation. Generated PDFs, HTML downloads, TeX logs, caches, earlier ZIPs and temporary typesetting checks are excluded. The mutable local results/review_release_check.json report is excluded; the release is verified separately before and after the read-only check.

Any numerical rerun or source edit creates a working tree differing from this frozen release and should fail --check-only until a new version is built. To freeze the current source after completing edits, run:

```text
python experiments/build_review_release.py
```

The builder emits v1.0.3-review, extracts it to a fresh directory, verifies the manifest, runs --check-only and verifies again. Use a new version identifier for future changed releases rather than overwriting a released record.

## Numerical and figure reproduction

```text
python experiments/reproduce_major_revision.py
python experiments/reproduce_major_revision.py --fresh
```

The first command resumes saved checkpoints, reconstructs figures/tables and applies the final manuscript layers. It includes the matched-grid cost benchmark, whose measured seconds vary by workstation. The second archives results/major_revision before recomputation. Both deliberately use the supplied frozen baseline inputs in results/boundary_study and configs/frozen_switch_controls.json. They do not claim regeneration from no data. Earlier baseline generation is separately available through experiments/reproduce_boundary_study.py; external comparison downloads are not required for the current major-revision pipeline.

Use the current entry point for the final paper: legacy pilot/report entry points can overwrite paper sources with historical versions. Numerical differences across BLAS, FFT implementations and library versions may occur; root refinement, explicit tolerances and statistical seeds are archived. No downloaded author code is executed.

## Manuscript and history

Compile paper/manuscript.tex and paper/supplement.tex in the existing LaTeX editor, with paper/iopjournal.cls present. Current figures have PNG, SVG and EPS source/export versions. The formal supplement retains derivations, convergence, full statistics, prospective validation and reproduction details. Superseded pilot figures and external replay notes remain under docs/research_history and the results directories, without being included in the formal supplement.

## Public deposition still required

A repository owner and an authenticated GitHub/Zenodo account are needed to publish. Before submission, publish this exact version (or a documented successor), verify anonymous-access downloads, select a suitable license, and replace the truthful unpublished status in the manuscript with the actual accessible record. If double-anonymous review is chosen, follow QST's author-choice review policy and the journal's guidance for anonymous data access. Do not invent a DOI or publish identifiable metadata under an assumed identity.
