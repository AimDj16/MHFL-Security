from types import SimpleNamespace
import numpy as np
import torch

from src.attacks.cici_iot2023_targeted_backdoor import (
    CICIOT2023_CLASS_INDEX,
    build_cici_iot2023_targeted_backdoor_factory,
)


def test_cici_iot2023_factory_poisons_only_selected_ddos_samples() -> None:
    # labels: DDoS(1), Benign(0), DDoS(1), DoS(2), DDoS(1)
    repository_data = SimpleNamespace(
        train_labels=np.array([1, 0, 1, 2, 1], dtype=np.uint8)
    )
    factory = build_cici_iot2023_targeted_backdoor_factory(
        repository_data=repository_data,
        master_seed=17,
        poison_fraction=1.0,
        trigger_feature_indices=(0, 16, 32),
        trigger_values=(-1.0, 0.0, 2.0),
        source_class="ddos",
        target_class="benign",
    )
    assignment = factory(client_id=3, client_positions=np.arange(5))

    features = torch.zeros((5, 33), dtype=torch.float32)
    labels = torch.tensor([1, 0, 1, 2, 1], dtype=torch.long)
    result = assignment.batch_attack(
        features=features, labels=labels, sample_ids=np.arange(5)
    )

    assert assignment.eligible_samples == 3
    assert assignment.selected_samples == 3
    assert result.modified_samples == 3
    assert result.labels.tolist() == [0, 0, 0, 2, 0]
    assert result.features[0, [0, 16, 32]].tolist() == [-1.0, 0.0, 2.0]
    assert torch.equal(result.features[1], features[1])
    assert CICIOT2023_CLASS_INDEX["ddos"] == 1
    assert CICIOT2023_CLASS_INDEX["benign"] == 0