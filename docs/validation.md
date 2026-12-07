# Release Validation

## 0.1.0

- The first final release provides an English PyPI description, model reference, and user guides.

## November 29, 2026 · 0.1.0a13

- Passed 56 CPU tests covering interrupted downloads, SHA256 checks after a complete transfer, cache reuse for shared weights and archives, and prefetching runtime dependencies.
- Audited 67 model configurations, 62 automatic download assets, and 16 source URLs. Downloaded and verified nine MatterGen configuration files from a mirror. Checked large weights and archives using upstream metadata, file headers, or existing local files.

## November 23, 2026 · 0.1.0a6

- Passed 38 CPU tests. Installed the wheel in an isolated virtual environment, passed `pip check`, and previewed CSP and DNG batch runs offline.
- Ran the packaged CLI with Crystalite MP20 on an H100. The test used three built-in ICTS samples and two candidates per sample across three batches. The eight-step sampling run took 3.95 seconds and produced six CIFs.
- CPU evaluation reported match-rate bounds after two matching timeouts were recorded as unknown. A separate check against the same reference structure returned a match with a normalized RMSD of about `2.13e-6`.
- Wheel SHA256 was `0add74e1f965a6b39706cbebda9c569d9f488df64c1f0902bc2314853a59a98b`.

## November 23, 2026 · 0.1.0a5

- Passed 34 CPU tests covering offline examples for 58 integrated configurations, publication metadata for 67 configurations, download previews, partial transfers, the hierarchical model library, and compatibility with older directory layouts.
- Installed the wheel in an isolated virtual environment and passed `pip check`. Verified the Python import, both CLI entry points available at the time, runtime and model library configuration, and offline previews from outside the source directory.
- Checked weight manifests and existing verification records. The proposed shared environments and per-model GPU runs remained pending.
- Wheel SHA256 was `379308f01f04fce575f20d72b0ce5994f2fb28c93f12f8563382c4173c1a54a7`.

## November 21, 2026 · 0.1.0a3

- Installed the wheel in an isolated virtual environment. Verified Python import and offline previews, and passed 29 CPU tests.
- Generated one three-atom structure using `generate()` and an existing CrystalDiT runtime for `dng_crystaldit_mp20` on an H100. The native 1,000-step run took 7.75 seconds and covered one configuration and one seed.
- Wheel SHA256 was `991fcd14360713f66abc4fdede2ad6cee182937f7d93c67c522a79503c246ce5`.

## October 27, 2026 · 0.1.0a1

- Passed 24 CPU interface and execution tests covering model discovery, exact compositions, plans for 53 configurations, required conditions and crystal system codes, parameter validation, dry runs, local paths, configuration persistence, partial transfers, hashing, archive member handling, subprocess failures, and attempt records after timeouts.
- Verified that the worker skips model imports and GPU access when all inputs are unsupported. Tests with missing runtime dependencies verified that the worker preserves attempt records on failure.
- Installed the wheel in a clean virtual environment and verified the import, CLI, model discovery, and plans with `python -I` outside the source directory. Parsed the source with Python 3.10 syntax rules.
- Checked local weight and configuration file sizes, source entry points, and data paths for 53 configurations. Verified hashes for nine original adapter scripts and their packaged copies. See [adapter provenance](adapter_provenance.json).
- Checked CrystalFlow release metadata against the existing ZIP size and SHA256. Other download URLs came from existing asset records.

## Validation Scope

Model cards describe adapter integration and record package-level GPU validation separately. The GPU results above apply to the named configurations, releases, environments, inputs, and seeds. Clean installation and representative model tests are still needed for the proposed shared runtimes. See [runtime environments](environments.md).
