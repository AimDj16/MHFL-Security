# RC-04A and RC-04B | Clean CPU qualification on PC02

Use a fresh clone with core.autocrlf=false. Run test_qualification.py then qualify.py with a new direct child of the user's MHFL-audits directory. Use the existing PC02 Python interpreter with -I -B. The parent must be the qualified RC-03C revision. The runner checks all 24 RC-02 decision hashes and the Git diff before and after the workload.

RC-04A checks import compatibility in separate child processes against the pinned DataHub adapter and two isolated FedAggHub installations. The script uses Git and pip with temporary directories. It requires access to both dependency repositories and the package index. It does not update the installed study environment. The actual Python, NumPy and PyTorch versions are recorded. This qualifies the observed PC02 CPU combination only.

| Domain | FedAggHub | Synthetic test modules | Cases |
|---|---|---|---:|
| IDS | dev8 | clean_matrix, ids_matrix, e60k, e60p | 17 |
| IDS | dev9 | e60j, tier_matrix | 8 |
| Images | dev8 | image_e60a, image_e60b, capacity, resnet_pilot, night192, rolex_cycle | 24 |
| Images | dev9 | kd192 | 2 |

RC-04B exercises the existing clean modules under experiments/benign. The modular package is checked for imports. This does not demonstrate full migration to the modular package. Small CPU fixtures may perform local training and temporary checkpoint round trips. Exclusions are the two Windows CUDA cases and the optional E511 reference archive case. Unexpected skips, count drift, failed imports and test failures block the success report. Retain qualification.json, qualification.sha256 and the console transcript.

No study queue, live archive, reserved test dataset or production launcher is required. No GPU equivalence, independent result backup, production checkpoint migration or release is certified. The frozen IDS and image budgets remain 256 and 192 rounds respectively.
