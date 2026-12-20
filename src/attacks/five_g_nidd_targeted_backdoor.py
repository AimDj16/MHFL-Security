from __future__ import annotations

from src.attacks.targeted_backdoor import (
    TargetedBackdoorClientAttackFactory,
    TrainingLabelData,
)

FIVE_G_NIDD_NUM_FEATURES = 89
FIVE_G_NIDD_NUM_CLASSES = 9
FIVE_G_NIDD_NUM_CLIENTS = 50

FIVE_G_NIDD_CLASS_INDEX = {
    "benign": 0,
    "icmp_flood": 1,
    "udp_flood": 2,
    "syn_flood": 3,
    "http_flood": 4,
    "slowrate_dos": 5,
    "syn_scan": 6,
    "tcp_connect_scan": 7,
    "udp_scan": 8,
}

# Default A2 attack: a volumetric flood -> benign
DEFAULT_SOURCE_CLASS = "udp_flood"   # index 2
DEFAULT_TARGET_CLASS = "benign"      # index 0


def build_five_g_nidd_targeted_backdoor_factory(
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
        source_class_index=FIVE_G_NIDD_CLASS_INDEX[source_class],
        target_class_index=FIVE_G_NIDD_CLASS_INDEX[target_class],
        poison_fraction=poison_fraction,
        trigger_feature_indices=trigger_feature_indices,
        trigger_values=trigger_values,
        dataset_id="5g_nidd",
        num_features=FIVE_G_NIDD_NUM_FEATURES,
        num_classes=FIVE_G_NIDD_NUM_CLASSES,
        num_clients=FIVE_G_NIDD_NUM_CLIENTS,
    )