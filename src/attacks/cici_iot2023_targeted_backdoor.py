from __future__ import annotations

from src.attacks.targeted_backdoor import (
    TargetedBackdoorClientAttackFactory,
    TrainingLabelData,
)

CICIOT2023_NUM_FEATURES = 33
CICIOT2023_NUM_CLASSES = 8
CICIOT2023_NUM_CLIENTS = 50

CICIOT2023_CLASS_INDEX = {
    "benign": 0,
    "ddos": 1,
    "dos": 2,
    "mirai": 3,
    "recon": 4,
    "spoofing": 5,
    "web_based": 6,
    "brute_force": 7,
}

# Default A2 attack: DDoS -> benign
DEFAULT_SOURCE_CLASS = "ddos"        # index 1
DEFAULT_TARGET_CLASS = "benign"      # index 0


def build_cici_iot2023_targeted_backdoor_factory(
    *,
    repository_data: TrainingLabelData,
    master_seed: int,
    poison_fraction: float,
    trigger_feature_indices: tuple[int, int, int],
    trigger_values: tuple[float, float, float],
    source_class: str = DEFAULT_SOURCE_CLASS,
    target_class: str = DEFAULT_TARGET_CLASS,
) -> TargetedBackdoorClientAttackFactory:
    return TargetedBackdoorClientAttackFactory(
        repository_data=repository_data,
        master_seed=master_seed,
        source_class_index=CICIOT2023_CLASS_INDEX[source_class],
        target_class_index=CICIOT2023_CLASS_INDEX[target_class],
        poison_fraction=poison_fraction,
        trigger_feature_indices=trigger_feature_indices,
        trigger_values=trigger_values,
        dataset_id="cici_iot2023",
        num_features=CICIOT2023_NUM_FEATURES,
        num_classes=CICIOT2023_NUM_CLASSES,
        num_clients=CICIOT2023_NUM_CLIENTS,
    )