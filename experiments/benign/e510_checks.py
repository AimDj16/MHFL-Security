"""Archive and input contracts for the paired ResNet-20 experiment."""
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np

PIN58 = "b0edfca135264c396c5e0ff45481ccb53036bb3e7891519a858d0b8418441ede"
DATASETS = ("cifar10", "fashion-mnist")
SCOPES = ("primary", "without_flags")


def images(x, name, normalisation):
    if name == "cifar10" and x.shape[1:] == (3, 32, 32):
        return x
    if name != "fashion-mnist" or x.shape[1:] != (1, 28, 28):
        raise ValueError("Unexpected input")
    # Black in raw pixels, expressed in the adapter's normalised coordinates.
    black = -float(np.asarray(normalisation["mean"]).item()) / float(
        np.asarray(normalisation["std"]).item())
    result = np.full((len(x), 3, 32, 32), black, dtype=np.float32)
    result[:, :, 2:30, 2:30] = x
    return result


def verify(z):
    files = json.loads(z.read("SHA256.json"))
    if sorted(z.namelist()) != sorted([*files, "SHA256.json"]):
        raise ValueError("Unexpected ZIP membership")
    for name, expected in files.items():
        if hashlib.sha256(z.read(name)).hexdigest() != expected:
            raise ValueError("Digest mismatch " + name)
    return files


def compare(actual, expected):
    with np.load(io.BytesIO(actual), allow_pickle=False) as a, np.load(
            io.BytesIO(expected), allow_pickle=False) as b:
        x, y = (json.loads(str(z["record"])) for z in (a, b))
        keys = set(b.files) - {"record", "prediction"}
        def same(k):
            return a[k].dtype == b[k].dtype and np.array_equal(a[k], b[k])
        return dict(round=x["round"], metadata=all(x[k] == y[k] for k in
                    ("round", "batch", "epochs", "lr", "setting", "clients")),
                    parameters=bool(keys) and set(a.files) == set(b.files)
                    and all(same(k) for k in keys),
                    predictions=same("prediction"),
                    confusions=all(x[s]["confusion"] == y[s]["confusion"] for s in SCOPES))


def passed(rows):
    return [v["round"] for v in rows] == list(range(4)) and all(
        v[k] for v in rows for k in ("metadata", "parameters", "predictions", "confusions"))


def sidecar(path):
    with path.open("rb") as stream:
        value = hashlib.file_digest(stream, "sha256").hexdigest()
    target = Path(str(path) + ".sha256")
    if not target.exists():
        with target.open("x", encoding="ascii") as stream:
            print(value, file=stream)
    if target.read_text(encoding="ascii").strip().lower() != value:
        raise ValueError("Conflicting checksum")
    return value


def records(z, prefix, first):
    history = []
    for r in range(first, 193):
        with np.load(io.BytesIO(z.read(f"{prefix}/round-{r:03}.npz")), allow_pickle=False) as a:
            row = json.loads(str(a["record"]))
            if row["round"] != r:
                raise ValueError("Archive round mismatch")
            history.append(row)
    return history


def import_case(out, prior, prefix):
    # Keep original run context, execution policy and telemetry byte-for-byte.
    (out/prefix).mkdir(exist_ok=True)
    for n in prior.namelist():
        if n.startswith(prefix+"/"):
            path = out/n
            data = prior.read(n)
            if path.exists():
                if path.read_bytes() != data:
                    raise ValueError("Conflicting imported file")
            else:
                tmp = path.with_suffix(".import")
                tmp.write_bytes(data)
                tmp.rename(path)
    return records(prior, prefix, 0)


