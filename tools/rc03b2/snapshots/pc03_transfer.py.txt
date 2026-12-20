"""Transfer only the 17 pinned development artefacts. Run locally on each PC."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import zipfile

HUB = 'b21a0917906e8bc97ca92642addfe00afa2fab49'
LOCK = '663c8c426e1f234879da1bbcda87d9a0aa591cf317fed9bcfd5d9e69e3637b90'
META = 'reports/image-classification/research_qualification/idqp-05ab-v1/'+HUB+'/'
HAND = META+'handoff.json'
PINS = {
    "processed/cifar10/hpa-dev-v1/development.npy": "22c44d0eea95c40e4305865776b52be8bb2c4d033ed5949a7f4c54f02b5edcda",
    "processed/cifar10/hpa-dev-v1/development_ids.npy": "cd426e270af14518e29205bbf72d0c4bd38902118ad1479bff56652061c39b03",
    "processed/cifar10/hpa-dev-v1/development_labels.npy": "aa0c9e8daa56dca8b2662a696da2315286f2bb58f2cff5f68043f05f427a8176",
    "processed/cifar10/hpa-dev-v1/preparation.json": "f63bd7654a58ec35a457e231b1c76586b6dda2fcb6eac68bf8dc375dced8cf8b",
    "processed/cifar10/hpa-dev-v1/train.npy": "f1c98fef5e85d80cb3a2903300172ba63a18da4ccdb252a587fe068ca9902119",
    "processed/cifar10/hpa-dev-v1/train_ids.npy": "f482c3eff4244996d7e4390420c4a9bb4570b4f9951109eee7685a25322a4889",
    "processed/cifar10/hpa-dev-v1/train_labels.npy": "b7421b43d62007e91f08fb714379669d930a929f916c86924ca68e9351cb7494",
    "processed/fashion-mnist/dev-v1/development.npy": "ec05c7d97229675116eb6be564c98d833ab28e417a978b1da433b15c3754dc9d",
    "processed/fashion-mnist/dev-v1/development_ids.npy": "7aaa8dbb9cf178f8bc8e9a0426e8a2fc4d632048dc761d6d55c81050b499b343",
    "processed/fashion-mnist/dev-v1/development_labels.npy": "2223875025b359833fece1b45f7ad139cf0c77bff97f02c69533e2c78c270a8f",
    "processed/fashion-mnist/dev-v1/preparation.json": "1b6efcb41126a1da9e6ae10dafa46f55a6bfed5e9e6c2ebc197b7d1a5348f0e4",
    "processed/fashion-mnist/dev-v1/train.npy": "8d59b4f7593df893b35aa12237395b09e48b6d23dfa365f72aa4d8563024e8fb",
    "processed/fashion-mnist/dev-v1/train_ids.npy": "92aa3afc7fbff7a77dae5127cef945447e8183bb9d1503ed68d2b10557aff91b",
    "processed/fashion-mnist/dev-v1/train_labels.npy": "28bafaa35daa3b3df0d6f8870b83fae891d2dc90ee797e9f4f6958aed0f54a9d"
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def members(raw):
    check(hashlib.sha256(raw).hexdigest()==LOCK,'Unexpected handoff SHA256')
    doc = json.loads(raw)
    pins = {**PINS,HAND:LOCK}
    for d in ('fashion-mnist','cifar10'):
        adapter = doc['adapters'][d]
        check(adapter['file']==d+'-adapter-v1.json','Adapter name')
        pins[META+adapter['file']] = adapter['sha256']
    return pins


def validate(z):
    pins = members(z.read(HAND))
    check(sorted(z.namelist())==sorted(pins),'Unexpected ZIP membership')
    for name,expected in pins.items():
        with z.open(name) as stream:
            check(hashlib.file_digest(stream,'sha256').hexdigest()==expected,'Incorrect file '+name)
    return pins


def export(root, bundle):
    pins = members((root/HAND).read_bytes())
    for name,h in pins.items():
        check(digest(root/name)==h,'Source mismatch '+name)
    if not bundle.exists():
        with tempfile.TemporaryDirectory(dir=bundle.parent) as tmp:
            archive = Path(tmp)/'staged.zip'
            with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
                for name in pins:
                    z.write(root/name,name)
            with zipfile.ZipFile(archive) as z:
                validate(z)
            archive.rename(bundle)  # Windows rejects existing targets
    with zipfile.ZipFile(bundle) as z:
        validate(z)
    print('PASS PC01 17 verified files. Wait for sync:',bundle)


def install(root,bundle):
    check(bundle.is_file(),'Wait for sync or copy the ZIP to '+str(bundle))
    with zipfile.ZipFile(bundle) as z:
        pins = validate(z)
        for name,h in pins.items():
            target = root/name
            if target.exists():
                check(digest(target)==h,'Refusing to overwrite '+str(target))
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            for name,h in pins.items():
                target = root/name
                if target.exists():
                    continue
                stage = Path(tmp)/'pending'
                with z.open(name) as src, stage.open('xb') as dst:
                    shutil.copyfileobj(src,dst)
                check(digest(stage)==h,'Staging mismatch '+name)
                target.parent.mkdir(exist_ok=True,parents=True)
                stage.rename(target)
        for name,h in pins.items():
            check(digest(root/name)==h,'Installed file mismatch '+name)
    print('PASS PC03 17 verified files installed or already identical')


if __name__=='__main__':
    import sys
    host = os.environ.get('COMPUTERNAME')
    action = {'STU-CZC6237384':export,'STU-CZC623738S':install}[host]
    folder = Path(sys.argv[1])
    check(folder.is_dir(),'Transfer folder not found')
    action(Path(r'D:\ResearchData\DataHub'),folder/'MHFL-Images-b21a091-v1.zip')
