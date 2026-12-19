"""Generate portable, non-timing fingerprints from the PC01 E5.8 archive."""
import hashlib
import io
import json
from zipfile import ZipFile
from pathlib import Path

import numpy as np
from e510_checks import PIN58, verify


def fingerprint(blob):
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        row = json.loads(str(z["record"]))
        h = hashlib.sha256()
        for name in sorted(set(z.files)-{"record","prediction"}):
            arr = z[name]
            h.update(json.dumps([name,arr.dtype.str,arr.shape]).encode())
            h.update(arr.tobytes())
        def canonical(value):
            return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()
        return dict(round=row["round"],parameters=h.hexdigest(),
                    prediction=canonical(z["prediction"].tolist()),
                    confusions=canonical([row[s]["confusion"] for s in ("primary","without_flags")]),
                    clients=canonical(row["clients"]))


def build(path):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest()!=PIN58:
            raise ValueError("Expected original PC01 E5.8 archive")
    with ZipFile(path) as z:
        verify(z)
        proof = dict(archive=PIN58,runtime=json.loads(z.read("run.json")),checks={})
        for seed in (42,211):
            base = f"cifar10-{seed}-HOMO-ResNet20"
            mark = json.loads(z.read(base+"/allocation.json"))
            if json.loads(z.read(base+"/execution.json"))["lanes"]!=1:
                raise ValueError("Unexpected reference execution policy")
            proof["checks"][str(seed)] = dict(allocation=mark["allocation"],
                calibration=hashlib.sha256(np.asarray(mark["calibration_positions"],dtype="<i8").tobytes()).hexdigest(),
                rounds=[fingerprint(z.read(f"{base}/round-{r:03}.npz")) for r in range(4)])
        return proof


if __name__=="__main__":
    import sys
    print(json.dumps(build(Path(sys.argv[1])),indent=2,sort_keys=True))
