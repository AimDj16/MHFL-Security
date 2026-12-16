from types import SimpleNamespace

import numpy as np
import torch

from src.attacks.ton_iot_targeted_backdoor import (
    TON_IOT_CLASS_INDEX,
    build_ton_iot_targeted_backdoor_factory,
)


def test_ton_iot_factory_poisons_only_selected_backdoor_samples() -> None:
    repository_data = SimpleNamespace(
        train_labels=np.array([1, 0, 1, 2, 1], dtype=np.uint8)
    )
    factory = build_ton_iot_targeted_backdoor_factory(
        repository_data=repository_data,
        master_seed=17,
        poison_fraction=1.0,
        trigger_feature_indices=(0, 40, 908),
        trigger_values=(-1.0, 0.0, 2.0),
    )
    assignment = factory(
        client_id=3,
        client_positions=np.arange(5),
    )

    features = torch.zeros((5, 909), dtype=torch.float32)
    labels = torch.tensor([1, 0, 1, 2, 1], dtype=torch.long)

    result = assignment.batch_attack(
        features=features,
        labels=labels,
        sample_ids=np.arange(5),
    )

    assert assignment.eligible_samples == 3
    assert assignment.selected_samples == 3
    assert result.modified_samples == 3
    assert result.labels.tolist() == [0, 0, 0, 2, 0]
    assert result.features[0, [0, 40, 908]].tolist() == [-1.0, 0.0, 2.0]
    assert torch.equal(result.features[1], features[1])
    assert TON_IOT_CLASS_INDEX["backdoor"] == 1
    assert TON_IOT_CLASS_INDEX["normal"] == 0


def test_ton_iot_respects_poison_fraction() -> None:
    """With poison_fraction=0.5 and 4 eligible samples, exactly 2 are poisoned."""
    repository_data = SimpleNamespace(
        train_labels=np.array([1, 1, 1, 1, 0], dtype=np.uint8)
    )
    factory = build_ton_iot_targeted_backdoor_factory(
        repository_data=repository_data,
        master_seed=17,
        poison_fraction=0.5,
    )
    assignment = factory(client_id=0, client_positions=np.arange(5))

    features = torch.zeros((5, 909), dtype=torch.float32)
    labels = torch.tensor([1, 1, 1, 1, 0], dtype=torch.long)

    result = assignment.batch_attack(
        features=features, labels=labels, sample_ids=np.arange(5)
    )

    assert assignment.eligible_samples == 4
    assert assignment.selected_samples == 2
    assert result.modified_samples == 2
    # Exactly two labels flipped to 0 (the benign sample was already 0)
    assert result.labels.tolist().count(0) == 3