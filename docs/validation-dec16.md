# Local GPU smoke tests

RTX 5090, one requested candidate per entry, seed 1020. Latest available results after retries, using locally prepared runtimes, assets and launch wrappers. Zatom-2 was converted again from its original compressed output. Results do not establish clean installation or model accuracy. The last column counts pinned files for automatic retrieval. See [asset instructions](extensions.md).

| Entry | Outcome | Files |
|---|---|---|
| diffcsp_pp | generated | 0 |
| unigenx | generated | 1 |
| crystalgrw | generated | 0 |
| sgequidiff | generated | 0 |
| sgfm | generated | 0 |
| opal_csp | generated | 1 |
| crystalreasoner | composition_mismatch | 12 |
| miad | generated | 0 |
| crystallm_pi_csp | generated | 5 |
| crystallm_pi_dng | generated | 5 |
| alm | generated | 0 |
| wyformer | wyckoff | 10 |
| zatom_1 | generated | 1 |
| zatom_2 | generated | 1 |
| llamat_2_cif | generated | 13 |
| llamat_3_cif | invalid_structure | 14 |
| omatgrpo | generated | 2 |
| crystext | composition_mismatch | 23 |
| mattergpt | slices_pending_decode | 8 |
| crys_jepa | generated | 0 |
| diffcrysgen | generated | 0 |
| mattergen_e | generated | 0 |
| orbitol | generated | 16 |
| crystalrepa | generated | 3 |
| matinvent | generated | 0 |
| tfmat | generated | 2 |
| chemeleon2 | generated | 2 |
| plaid_pp | generated | 7 |
| adit | generated | 3 |
| symmcd | generated | 2 |
| flowmm_community | generated | 0 |
