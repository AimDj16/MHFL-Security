from __future__ import annotations

from src.attacks.targeted_backdoor import (
    TargetedBackdoorClientAttackFactory,
    TrainingLabelData,
)

TON_IOT_NUM_FEATURES = 909
TON_IOT_NUM_CLASSES = 10
TON_IOT_NUM_CLIENTS = 50

TON_IOT_CLASS_INDEX = {
    "normal": 0,
    "backdoor": 1,
    "ddos": 2,
    "dos": 3,
    "injection": 4,
    "mitm": 5,
    "password": 6,
    "ransomware": 7,
    "scanning": 8,
    "xss": 9,
}

# Default A2 attack: backdoor traffic -> normal
DEFAULT_SOURCE_CLASS = "backdoor"   # index 1
DEFAULT_TARGET_CLASS = "normal"     # index 0

# Trigger feature indices guaranteed to be inside the 909-dim ToN-IoT space.
DEFAULT_TRIGGER_FEATURE_INDICES = (0, 40, 908)
DEFAULT_TRIGGER_VALUES = (-1.0, 0.0, 2.0)


def build_ton_iot_targeted_backdoor_factory(
    *,
    repository_data: TrainingLabelData,
    master_seed: int,
    poison_fraction: float,
    trigger_feature_indices: tuple[int, int, int] = DEFAULT_TRIGGER_FEATURE_INDICES,
    trigger_values: tuple[float, float, float] = DEFAULT_TRIGGER_VALUES,
    source_class: str = DEFAULT_SOURCE_CLASS,
    target_class: str = DEFAULT_TARGET_CLASS,
) -> TargetedBackdoorClientAttackFactory:
    return TargetedBackdoorClientAttackFactory(
        repository_data=repository_data,
        master_seed=master_seed,
        source_class_index=TON_IOT_CLASS_INDEX[source_class],
        target_class_index=TON_IOT_CLASS_INDEX[target_class],
        poison_fraction=poison_fraction,
        trigger_feature_indices=trigger_feature_indices,
        trigger_values=trigger_values,
        dataset_id="ton_iot",
        num_features=TON_IOT_NUM_FEATURES,
        num_classes=TON_IOT_NUM_CLASSES,
        num_clients=TON_IOT_NUM_CLIENTS,
    )