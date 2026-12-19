# E6.0 study index

The IDS and image studies share this integration branch. Their historical paths, dependencies and evidence remain separate. Use the links below to navigate the studies. The root README documents the original pilot.

| Study | Start here | Evidence and scope |
| --- | --- | --- |
| IDS, 5G-NIDD and ToN-IoT | [Configuration review](docs/methodology/E60V.md) · [Registry](docs/methodology/E60S.md) | [Frozen clean reference](docs/methodology/E60HI.md) · [Additional homogeneous capacities](docs/methodology/E60K.md) · [Replay qualification](docs/methodology/E60U.md) |
| Images, CIFAR-10 and Fashion-MNIST | [192-round study](experiments/benign/IMAGES192.md) · [PC03](experiments/benign/PC03.md) | [Pair qualification](docs/image-pair-qualification.md) · [Image matrix](docs/image-clean-matrix.md) |

## Provenance

| Parent | Branch | Revision |
| --- | --- | --- |
| IDS | audit/e60v-clean-ids | [c52e987604956e58c9ac20809d46a39bfbebf55d](https://github.com/AimDj16/MHFL-Security/tree/c52e987604956e58c9ac20809d46a39bfbebf55d) |
| Images | development/images-night-192-20261219 | [435596148b115f3740ce124b27e3ec6df4dbf869](https://github.com/AimDj16/MHFL-Security/tree/435596148b115f3740ce124b27e3ec6df4dbf869) |

The common ancestor is `fd77814259586bbea1605e93e8f3b4439bac897d`. The two parents changed disjoint paths. The integrated tree takes the IDS version of `experiments/benign/clean_matrix.py` and the image version of `experiments/benign/test_capacity.py`. Both deserve regression testing before adopting this revision on workstations.

## Using this branch

- Use a fresh directory to inspect the integration. Leave active workstations on the exact revisions recorded in their original launch transcripts. Continue interrupted runs with their original checkout, environment and evidence.
- Keep original branches available. The image launcher also references the PC03 transfer helper at `28ea058f63b38eeec4f23b6da2e375a66ea7e252` when importing a bundle. Its separate checkout remains part of the reproducibility record.
- Retain results, checkpoints, transcripts and checksum sidecars outside Git. For each completed run, record the host, run identifier, source revision, environment, archive digest and independently verified backup location. Never overwrite an earlier attempt.
- Before using this branch experimentally, verify each study separately in an isolated workspace. Check the applicable tests, clean replay, output inventory and backup readback. Keep separate qualification records for each host and domain. The merge grants no runtime approval.
