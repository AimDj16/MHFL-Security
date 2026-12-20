# A1 for ten-class image benchmarks

This opt-in port of the supplied Python module retains the plan, client factory
and callable batch view. It uses MHFL-Security's LocalMLP interface. Existing
runners remain unchanged. No command here starts a federated study.

| Dataset key | Data source | Input | Development split |
|---|---|---|---|
| fashion-mnist | Existing fashion.data and its cache or DataHub root | 784 | Existing 6,000 images |
| mnist | Local torchvision MNIST training set | 784 | Floor of 10% per class |
| cifar10 | Local torchvision CIFAR10 training set | 3,072 | 5,000 images |

MNIST and CIFAR-10 use stratified holdouts with NumPy seed 211 and flattened
float32 pixels scaled to [0,1]. This is a new split convention for these two
datasets. CIFAR-10 uses HWC order. Keep the split digest with the results.
No official test set is loaded. The ten-output MLP excludes CIFAR-100.
Class indices are dataset-specific. No source, target or fraction is preset.

## Dependencies and verification

From the repository root use the existing PyTorch and NumPy environment.
Fashion requires the original FedAggHub environment. MNIST and CIFAR-10 also
require torchvision compatible with the installed PyTorch build. Their loaders
expect previously downloaded training files in the specified cache.

    python experiments/benign/test_vision_a1.py -v

The offline tests use synthetic observations and exercise LocalMLP. The CUDA
test runs only with CUDA hardware. Optional torchvision checks mock the
dataset constructors. No model checkpoints or result files are written.

## Image training interface

From experiments/benign, with the study parameters and the existing image
allocation supplied by the caller, the interface for a Fashion-MNIST batch is

    from vision_a1 import TargetedLabelFlipClientAttackFactory

    study = TargetedLabelFlipClientAttackFactory(
        "fashion-mnist", cache, root=data_root, master_seed=seed,
        source=source_index, target=target_index, fraction=beta)
    model = study.model(seed, device)
    view = study(client_id, client_positions)
    (pixels, labels), changed = view(model, batch_positions)

Use indices into study.y after the split, never indices relative to a shuffled
batch. Reuse a view for the same client. For clean comparisons use
model.client_batch(batch_positions, study.y). The batch view returns a pair
accepted by LocalMLP.fit and a count of affected occurrences. The model owns
device placement. No optimiser, aggregation, participation or evaluation
policy is set here. The view rejects foreign positions and models from
another factory. Treat training pixels and labels as immutable.

## Reproducibility and interpretation

The original external seed helper was unavailable. A dataset-specific SHA-256
priority replaces it. This port does not reproduce the original selection
bit for bit. Priorities are stable for a fixed seed, class pair and training
cache. Changing client allocations can change selections. Each plan stores
sorted immutable positions, their little-endian int64 SHA-256, the eligible
count and the realised fraction. Counts round down with no minimum. A client
with no eligible observations has a realised fraction of zero. An empty
client allocation is invalid. Record unique selections separately from repeated
batch occurrences. Selection hashes do not authenticate image content.

The factory is scoped to the listed image benchmarks. It does not accept
arbitrary label tables or IDS repositories. It does not choose affected
clients, implement the YAML calibration study, or measure attack success.
