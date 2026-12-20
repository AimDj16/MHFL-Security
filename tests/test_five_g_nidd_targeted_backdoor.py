from types import SimpleNamespace
import numpy as np
import torch

from src.attacks.five_g_nidd_targeted_backdoor import (
    FIVE_G_NIDD_CLASS_INDEX,
    build_five_g_nidd_targeted_backdoor_factory,
)


def test_five_g_nidd_factory_poisons_only_selected_udp_flood_samples() -> None:
    # labels: UDPFlood(2), Benign(0), UDPFlood(2), SYNFlood(3), UDPFlood(2)
    repository_data = SimpleNamespace(
        train_labels=np.array([2, 0, 2, 3, 2], dtype=np.uint8)
    )
    factory = build_five_g_nidd_targeted_backdoor_factory(
        repository_data=repository_data,
        master_seed=17,
        poison_fraction=1.0,
        trigger_feature_indices=(0, 40, 88),
        trigger_values=(-1.0, 0.0, 2.0),
        source_class="udp_flood",
        target_class="benign",
    )
    assignment = factory(client_id=3, client_positions=np.arange(5))

    features = torch.zeros((5, 89), dtype=torch.float32)
    labels = torch.tensor([2, 0, 2, 3, 2], dtype=torch.long)
    result = assignment.batch_attack(
        features=features, labels=labels, sample_ids=np.arange(5)
    )

    assert assignment.eligible_samples == 3
    assert assignment.selected_samples == 3
    assert result.modified_samples == 3
    assert result.labels.tolist() == [0, 0, 0, 3, 0]
    assert result.features[0, [0, 40, 88]].tolist() == [-1.0, 0.0, 2.0]
    assert torch.equal(result.features[1], features[1])
    assert FIVE_G_NIDD_CLASS_INDEX["udp_flood"] == 2
    assert FIVE_G_NIDD_CLASS_INDEX["benign"] == 0