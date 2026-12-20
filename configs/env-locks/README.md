# Study environments

The original root requirements remain for historical IDS callers. They are
not the complete qualification of the IMG-192 A1 worker:

| Study | External code pin | Where checked |
|---|---|---|
| IDS pilot | FedAggHub `cf4a32e9a95160c6771c9bbf145ea925c748fcd6`; DataHub `f6bd1540801b49d30a98de21a1981d0378be963d` | `requirements.txt`, `requirements-datahub.txt` |
| IMG-192 A1 | FedAggHub `6e49f2cc529520fed37ecca4af634550af3148ca`; DataHub `b21a0917906e8bc97ca92642addfe00afa2fab49` | Existing A1 launcher and `image_fl.py` |

Versioned install locks should be added only after a qualified environment
snapshot records Python, torch, CUDA, GPU, package versions, and import paths.
Do not infer an image lock from the IDS requirements.
