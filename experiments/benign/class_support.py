"""Read-only support audit. One row per allocation and true class in schema order."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from pilot import PIN, allocate


def population(root):
    if root is None:
        groups = np.arange(1200)
        groups[:100] //= 2
        return (tuple(f"class_{i}" for i in range(10)), np.arange(1200) % 10,
                groups, np.arange(150) % 10, np.arange(1200, 1350))
    from datahub.adapters.tabular import ton_iot_n5 as n5
    if n5.MANIFEST_SHA256 != PIN:
        raise ValueError("Wrong DataHub adapter")
    pop = n5.load_ton_iot_n5(root, category="processed")
    train, dev = (pop.get_partition(k).batch for k in ("train", "development"))
    return (pop.schema.class_names, train.labels.reshape(-1).astype("int64"),
            train.group_ids, dev.labels.reshape(-1).astype("int64"), dev.group_ids)


def shared(groups, values):
    """Mark rows in a group containing more than one distinct value."""
    _, first, inverse = np.unique(groups, return_index=True, return_inverse=True)
    different = values != values[first][inverse]
    return np.bincount(inverse[different], minlength=len(first))[inverse] > 0


def support(labels, groups, prefix):
    mixed = shared(groups, labels)
    for i in range(10):
        mask = labels == i
        yield {prefix+"_rows": int(mask.sum()),
               prefix+"_groups": len(np.unique(groups[mask])),
               prefix+"_mixed_groups": len(np.unique(groups[mask & mixed])),
               prefix+"_rows_in_mixed_groups": int((mask & mixed).sum())}


def audit(meta, root):
    source = "synthetic" if root is None else PIN
    plans = meta["allocations"]
    if (meta["source"] != source or meta["allocation_policy"] != "observation"
            or set(plans) != {f"{s}-{d}" for s in (42, 211) for d in ("iid", "skew")}):
        raise ValueError("Expected matching E1.3 source and four observation allocations")
    names, y, groups, dev, dev_groups = population(root)
    train_stats = list(support(y, groups, "train"))
    dev_stats = list(support(dev, dev_groups, "dev"))
    rows = []
    for key in ("42-iid", "42-skew", "211-iid", "211-skew"):
        seed, dist = key.split("-")
        strata = np.random.default_rng([int(seed), 90]).permutation(np.repeat(np.arange(3), 10))
        clients, report = allocate(y, groups, int(seed), dist == "skew")
        counts = np.asarray(report["counts"])
        report["strata"] = strata.tolist()
        report["stratum_counts"] = [counts[strata == w].sum(0).tolist() for w in range(3)]
        for field in ("allocation", "counts", "strata", "stratum_counts", "total_feature_groups",
                      "shared_feature_groups", "rows_in_shared_groups", "rows_assigned_once"):
            if plans[key].get(field) != report[field]:
                raise ValueError(f"{key} mismatch in {field}")
        split = shared(groups, clients)
        for i, name in enumerate(names):
            n = dev_stats[i]["dev_rows"]
            row = dict(source=source, setting=key, class_id=i, class_name=name,
                       **train_stats[i], **dev_stats[i], dev_one_row_pp=100/n if n else None,
                       train_groups_across_clients=len(np.unique(groups[split & (y == i)])),
                       clients_with_class=int(np.count_nonzero(counts[:, i])))
            for w, width in enumerate((8, 16, 32)):
                subset = counts[strata == w, i]
                row[f"train_rows_w{width}"] = int(subset.sum())
                row[f"clients_with_class_w{width}"] = int(np.count_nonzero(subset))
            rows.append(row)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--root", type=Path)
    src.add_argument("--synthetic", action="store_true")
    parser.add_argument("--allocation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = audit(json.loads(args.allocation.read_text()), args.root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Verified four allocations and wrote {len(rows)} class rows to {args.output}")
