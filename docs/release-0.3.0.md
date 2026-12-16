# InvDesTool 0.3.0

InvDesTool 0.3.0 brings **49 model families** to the same Python and command-line generation interface. Researchers can now try UniGenX and OPAL-CSP on a chosen composition or sample new crystals with DiffCSP++ and SGFM using the same `generate` command.

## What's new

- **21 newly listed models** — DiffCSP++, UniGenX, CrystalGRW, SGEquiDiff, SGFM, OPAL-CSP, CrystalReasoner, MiAD, CrystaLLM-π, ALM, WyFormer, Zatom-1, Zatom-2, LLaMat-2-CIF, LLaMat-3-CIF, OMatGRPO, CrysText, MatterGPT, Crys-JEPA, DiffCrysGen and MatterGen-E.
- **6 projects with existing upstream launchers** now support `generate` directly — Orbitol, CrystalREPA, TFMat, Chemeleon2, PLaID++ and MatInvent.
- **3 previously catalogued candidates** now have generation adapters — ADiT, SymmCD and FlowMM with community weights.

| Generation interface | Families | CSP | DNG | Total entries |
|---|---:|---:|---:|---:|
| Core registry | 19 | 31 | 31 | 62 |
| New adapters | 30 | 6 | 25 | 31 |
| Total | 49 | 37 | 56 | 93 |

CrystaLLM-π has separate entries for crystal structure prediction (CSP) and de novo generation (DNG). The totals exclude research-only listings and separate upstream commands. Family names follow the InvDesTool registry.

## Get started

```bash
python -m pip install --upgrade "InvDesTool==0.3.0"
invdestool models --runnable
invdestool extensions
invdestool info unigenx --json
invdestool generate unigenx --formula Ti2O4 --num-samples 4 --seed 1020 --dry-run
```

A dry run checks the request and lists missing local paths without loading the model. All 31 new entries accept a local weights directory through `--model-path`. For 20 entries, `invdestool download` can retrieve listed files and verify their SHA-256 digests. Some assets require manual download. See the [setup guide](https://github.com/WD928/InvDesTool/blob/main/docs/extensions.md) for source links, runtime requirements and directory layouts. The new adapters currently support individual requests and require a prepared backend environment.

## Validation

In local RTX 5090 tests with one requested candidate per new entry and seed 1020, 26 entries produced CIF files. WyFormer returned a Wyckoff representation and MatterGPT returned a SLICES string. Both require decoding for full geometries. CrystalReasoner and CrysText returned compositions that differed from the request. LLaMat-3-CIF produced an invalid structure. These checks cover execution and output handling only. See the [per-entry results](https://github.com/WD928/InvDesTool/blob/main/docs/validation-dec16.md).
