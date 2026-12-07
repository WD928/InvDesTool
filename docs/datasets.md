# Batch Runs and Custom Datasets

After installing InvDesTool, use its built-in dataset to preview a run. This command plans two candidates per sample for three samples and submits at most two candidates per batch.

```bash
invdestool run crystalite_mp20 invdestool-demo --num-samples 2 --batch-size 2 --dry-run
```

Submit a dataset with `idt.run()` or `invdestool run`. Generation uses the selected physical GPU and the model's runtime environment. Use `download=True` or `--download` to fetch missing weights and source code. Replace `invdestool-demo` with the path to your JSON file. The Python API also accepts a dictionary or a list of samples.

## CSP Datasets

Give each sample a unique string `id`. Supply `composition` as an exact formula with integer element counts or as a dictionary of element counts. For models that require conditions, include them under `conditions` in each sample. Save this example as `my-csp.json`.

```json
{
  "name": "my-csp",
  "task": "CSP",
  "cases": [
    {"id": "li2o", "composition": "Li2O", "num_samples": 2},
    {"id": "nacl", "composition": {"Na": 1, "Cl": 1}, "num_samples": 5},
    {"id": "mgo", "composition": "MgO"}
  ]
}
```

Run this command from the directory containing the file to preview the generation plan.

```bash
invdestool run crystalite_mp20 my-csp.json --num-samples 9 --batch-size 5 --dry-run
```

The output reports `{"li2o": 2, "nacl": 5, "mgo": 5}` in `sample_num_samples`. The `MgO` sample inherits the largest explicit count in the dataset, which is five. The 12 planned attempts fit into three batches of at most five candidates, so `planned_batches` is three.

For CPU structure matching after generation, add a `reference` to the sample, such as `"reference": "refs/li2o.cif"`. Relative CIF paths are resolved from the dataset file's directory. A reference can also be a dictionary with `atomic_numbers`, `lattice` in ångströms, and `frac_coords`. Match the reference cell's element counts to the input composition.

## DNG Datasets

Models that accept a target atom count can use a different `num_atoms` for each sample in a single run. For configurations that generate their own atom count, use `id` and any supported optional conditions or candidate count.

```python
import invdestool as idt

cases = [{"id": "size-6", "num_atoms": 6}, {"id": "size-10", "num_atoms": 10}]
plan = idt.run("dng_diffcsp_mp20", cases, num_samples=3, batch_size=4, dry_run=True)
print(plan["sample_num_samples"])
```

Both DNG samples inherit the run-level `num_samples=3`, producing `{'size-6': 3, 'size-10': 3}`.

## Per-Sample Candidate Counts

CSP and DNG samples can specify a positive integer `num_samples`. If any sample sets a count, samples without one inherit the largest explicit count in the dataset. If all samples omit the count, the run uses `idt.run(..., num_samples=N)` or `--num-samples N` from the CLI, with a default of one candidate per sample.

Pass a list of samples directly to Python to reproduce the candidate counts in the CSP command-line example.

```python
import invdestool as idt

cases = [
    {"id": "li2o", "composition": "Li2O", "num_samples": 2},
    {"id": "nacl", "composition": "NaCl", "num_samples": 5},
    {"id": "mgo", "composition": "MgO"},
]
plan = idt.run("crystalite_mp20", cases, num_samples=9, batch_size=5, dry_run=True)
print(plan["sample_num_samples"])
```

## Results and Metrics

- `samples.json` groups candidates, statuses, CIF paths, and reference matches by sample ID. `attempts.json` records every candidate's outcome and any failure reason.
- `dataset.json` records the inputs and a snapshot of the references. `metrics.json` records the summary, seed, batch size, and SHA256 of the dataset snapshot.
- `generation_rate` divides the number of candidates with successfully exported geometry by the total number of planned candidates. `samples.json` and `dataset.json` record the resolved count per sample. The `num_samples` field in `metrics.json` records the fallback count.
- For CSP samples with references, the metrics include MR@1, MR@K, and the mean best normalized RMSD among matched samples. `K` is the largest candidate count in the dataset. MR@K counts only samples with a reference and at least `K` planned candidates and is omitted when none qualify. Failed attempts count toward the metrics. Unknown outcomes due to match timeouts or interrupted sampling are reported as lower and upper bounds. The metrics record matching tolerances and time limits.

`batch_size` caps the candidates per batch. Record it alongside the seed to reproduce a generation run. If the sampler fails in a batch, completed batches are retained and candidates from unexecuted batches are recorded as unknown.

## Built-In Dataset Provenance

`invdestool-demo` includes ICTS entries `v5_00083`, `v5_00184`, and `v5_00020` for checking the workflow after installation. The reference structures come from Kamal Choudhary's NIST JARVIS-DFT 3D dataset (December 12, 2022 snapshot), published under CC BY 4.0. InvDesTool represents the selected structures as exact compositions and reference cell geometries. The package retains the upstream DOI, license link, and record IDs. [Samples and provenance](../src/invdestool/data/invdestool-demo.json)
