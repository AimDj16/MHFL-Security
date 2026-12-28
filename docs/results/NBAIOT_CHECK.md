# N-BaIoT as a third IDS dataset: checked, not used

28 December 2026. Tool: `tools/ids/check_nbaiot.py` (a9d908f), limits written before the data were read. Nothing was trained.
The reserved test part was not opened. Sample: natural9-500k-v1, 380,067 training rows, 37,043 development rows.

| Limit | Result |
|---|---|
| G1 enough rows per class | pass |
| G2 attack rows equal to a Benign row | pass (0.00 % in every class) |
| G3 rows equal to a row of another class | pass (0.00 % in every class) |
| G4 no row in training and development, after scaling and float32 | **fail: 8,008 development rows (21.6 %)** |

Why G4 matters: our training uses float32, so these development rows would have been seen in training. The DataHub split grouped equal
rows in float64. The partitions of 5G-NIDD and ToN-IoT group equal rows after float32, so the same rule holds for them.

Also seen, no limit: at least five covariance features follow the position in the recording file (rank correlation 1.00), and 48 % of the
gafgyt_udp rows have a Benign row as nearest neighbour (a hint, not a trained model).

**Decision of the owner, 28 December 2026:** N-BaIoT is not used in this paper. The limit was not changed after it failed. If the supervisor
asks for one more dataset, another one is chosen and checked first. Any other study that trains N-BaIoT in float32 needs a float32 split.
