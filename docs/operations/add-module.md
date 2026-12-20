# Adding an IDS or image module

1. Confirm ownership: DataHub provides dataset adapters; FedAggHub provides
   native aggregation; MHFL-Security owns study-specific interventions,
   orchestration and evidence.
2. Add a versioned study registration referring to frozen policy by digest.
   Specify the threat, eligible data, settings, seeds, schedule and metrics.
3. Implement a small interface in `ids/` or `images/`; retain existing
   client/sample IDs and native contribution semantics. Add a thin old-path
   wrapper only after its import and output contract is documented.
4. Add a deterministic synthetic contract test, a replay/serialization test,
   and a qualified integration gate if the module touches real adapters.
5. Add a launcher validating code/dependency hashes, data manifest, host,
   output path and archive checksum. Document resume and paired analysis.

For example, another image label intervention belongs under
`src/mhfl_security/images/attacks/` and receives a new study ID. Its manifest
should record selected clients, eligible and affected row counts, row digests,
seed and exposure rounds. It must not reuse frozen A1/A2 names for a different
mechanism. The old `image_attacks.py` remains callable until a golden replay
proves equivalence.
