from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import torch

from src.attacks.ton_iot_targeted_backdoor import (
    TON_IOT_NUM_FEATURES,
    build_ton_iot_targeted_backdoor_factory,
)


def main() -> None:
    # --- 1. Fake repository: 147,701 training samples, ToN-IoT-like label mix ---
    rng = np.random.default_rng(0)
    n = 147_701
    train_labels = rng.integers(0, 10, size=n, dtype=np.uint8)

    repository_data = SimpleNamespace(train_labels=train_labels)

    # --- 2. Build the factory (10% of eligible backdoor samples poisoned) ---
    factory = build_ton_iot_targeted_backdoor_factory(
        repository_data=repository_data,
        master_seed=17,
        poison_fraction=0.10,
        trigger_feature_indices=(0, 40, 908),
        trigger_values=(-1.0, 0.0, 2.0),
    )

    # --- 3. Simulate one client owning a slice of the training set ---
    client_id = 7
    client_positions = rng.choice(n, size=n // 50, replace=False)  # ~2954 samples
    assignment = factory(client_id=client_id, client_positions=client_positions)

    # --- 4. Build that client's batch and attack it ---
    features = torch.randn(len(client_positions), TON_IOT_NUM_FEATURES)
    labels = torch.tensor(train_labels[client_positions], dtype=torch.long)

    result = assignment.batch_attack(
        features=features,
        labels=labels,
        sample_ids=client_positions,
    )

    # --- 5. Report ---
    print(f"client_id                 : {client_id}")
    print(f"eligible (backdoor)       : {assignment.eligible_samples}")
    print(f"selected for poisoning    : {assignment.selected_samples}")
    print(f"modified by batch_attack  : {result.modified_samples}")

    flipped = (labels == 1).sum().item() - (result.labels == 1).sum().item()
    print(f"labels flipped 1 -> 0     : {flipped}")

    # Verify trigger was written only to selected rows
    if result.modified_samples > 0:
        # Locate first poisoned row
        poisoned_rows = (
            (result.features[:, 0] == -1.0)
            & (result.features[:, 40] == 0.0)
            & (result.features[:, 908] == 2.0)
        )
        print(f"rows carrying trigger     : {int(poisoned_rows.sum())}")
        first = int(torch.nonzero(poisoned_rows)[0].item())
        print(f"first trigger row labels  : {labels[first].item()} -> {result.labels[first].item()}")
        print(f"first trigger row values  : {result.features[first, [0, 40, 908]].tolist()}")


if __name__ == "__main__":
    main()