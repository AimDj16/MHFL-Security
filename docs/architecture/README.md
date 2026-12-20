# Modular research framework: migration boundary

The active experiment code still runs from `experiments/benign/`. This branch
introduces package and configuration boundaries without changing its imports,
training, attack behavior, checkpoint format, or archived results.

| Area | Responsibility |
|---|---|
| `src/mhfl_security/core` | Study-independent provenance, IDs, device and serialization contracts |
| `src/mhfl_security/ids` | IDS adapters, allocations, models, attacks and detectors |
| `src/mhfl_security/images` | Qualified image adapter, partition, ResNet20, clients, interventions and runtime |
| `src/mhfl_security/evaluation` | Shared paired metrics only after schema equivalence is shown |
| `src/mhfl_security/studies/{ids,images}` | Versioned orchestration, including the new read-only image qualification inspector |
| `src/mhfl_security/legacy` | Labelled historical examples while old paths remain callable |
| `configs` | Policy references, versioned study plans, host maps, environment locks |
| `launchers` | Thin future entry points; old PowerShell/Python paths remain available |
| `tests` | Existing tests staged by domain, plus new contract/replay gates |

Data handling and qualified dataset manifests belong to AI-Security-DataHub.
Native aggregation belongs to FedAggHub. This repository owns registrations,
orchestration, interventions, evaluation and evidence retention.

## Migration order

1. Inventory and hash frozen inputs and active/archive output. Reconcile
   divergent branches before selecting an integration base.
2. Introduce package contracts and read-only inspection tools (this branch).
3. Extract IDS modules one at a time behind unchanged old import/CLI paths,
   checking synthetic replay and archive schemas after each extraction.
4. After the stopped A1 wave's partial outputs and clean archives are safely
   inventoried, extract image modules behind wrappers with exact first-round
   and resume/replay checks. Do not rename old output directories.
5. Add new study launchers only for independently registered settings. Keep
   IMG-192 and `IMG-A1-100-v1` frozen; publish later amendments separately.

No placeholder package in this first slice claims to replace the legacy
implementation. See [parameter qualification](../operations/qualify-image-parameters.md)
and the [extension guide](../operations/add-module.md).
