"""PC02 only. Stage E5.6 inputs without touching the PC01 queue or IDS environment."""
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

DH = "b21a0917906e8bc97ca92642addfe00afa2fab49"
LOCK = "663c8c426e1f234879da1bbcda87d9a0aa591cf317fed9bcfd5d9e69e3637b90"
PINS = {
    "E52-HOMO-20261216-192200-620":"f40817f8e852b47c4a5515b0447e467356d9a58032ef6e3d8d81586afc1969fd",
    "E52B-CIFAR-20261216-200204-192":"47778676f509365b66a323201f901b3e5dbeb94c5c70f3ca2b9952280ff2fb56",
}
REPO = Path(r"D:\Research\DataHub-Images")
ROOT = Path(r"D:\ResearchData\DataHub")


def check(ok, reason):
    if not ok:
        raise ValueError(str(reason))


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def stage(source, dest, pin):
    """Publish by non-overwriting Windows rename after checking the staged file."""
    if dest.exists():
        check(digest(dest)==pin, "Existing file differs, preserved "+str(dest))
        return
    dest.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        p=Path(tmp)/"copy"
        if isinstance(source,bytes):
            p.write_bytes(source)
        else:
            shutil.copyfile(source,p)
        check(digest(p)==pin, "Copy mismatch "+str(dest))
        p.rename(dest)


def restore(raw,pin,encoder):
    for candidate in (raw,encoder(json.loads(raw))):
        if hashlib.sha256(candidate).hexdigest()==pin:
            return candidate
    raise ValueError("Original metadata digest unavailable. Use PC01 IDQP-05AB files.")


def main():
    check(platform.node()=="STU-CZC623738D" and os.name=="nt","Expected PC02")
    source=Path(sys.argv[1])
    def git(*args):
        return subprocess.check_output(["git","-C",str(REPO),*args],text=True).strip()
    check(git("rev-parse","HEAD")==DH and not git("status","--porcelain","--untracked-files=no"),"DataHub checkout")
    sys.path.insert(0,str(REPO))
    from scripts import image_adapter_v1 as a
    import torch, numpy as np, fedagghub
    check(torch.cuda.is_available(),"CUDA unavailable")
    env=dict(python=platform.python_version(),numpy=np.__version__,torch=str(torch.__version__),
             cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),gpu=torch.cuda.get_device_name(),
             fedagghub=fedagghub.__version__,datahub=DH,handoff=LOCK)
    print("PC02",env)
    check((torch.ones(4,4,device="cuda") @ torch.ones(4,4,device="cuda")).sum().item()==64,"CUDA computation")
    cloud=Path(os.environ["OneDriveCommercial"])/"MHFL-Security/experiments/image-classification/STU-CZC6237384"
    results=Path.home()/"MHFL-results"
    for name,pin in PINS.items():
        path=results/(name+".zip")
        stage(cloud/name/path.name,path,pin)
        with ZipFile(path) as z:
            run=json.loads(z.read("run.json"))
            for k,v in env.items():
                check(run.get(k)==v,(name,k,run.get(k),v))
            check(run["host"]=="STU-CZC6237384" and run["rounds"]==192,"Reference host or horizon")
        print("Reference PASS",path)
    folder=ROOT/"reports/image-classification/research_qualification/idqp-05ab-v1"/DH
    with ZipFile(results/(next(iter(PINS))+".zip")) as z:
        raw=restore(z.read("handoff.json"),LOCK,a.audit.encoded)
        doc=json.loads(raw)
        check(doc["commit"]==DH and doc["reserved_test_accessed"] is False and doc["training_performed"] is False,"Scope")
        metadata={"handoff.json":(raw,LOCK)}
        for name in ("fashion-mnist","cifar10"):
            lock=doc["adapters"][name]
            check(lock["file"]==name+"-adapter-v1.json","Filename")
            pin=lock["sha256"]
            blob=restore(z.read(name+"-adapter.json"),pin,a.audit.encoded)
            check(json.loads(blob)["dataset"]==name,"Wrong adapter")
            metadata[lock["file"]]=(blob,pin)
    for file,(blob,pin) in metadata.items():
        stage(blob,folder/file,pin)
        print("Metadata PASS",file,pin)
    for name,lock in doc["adapters"].items():
        check(name in ("fashion-mnist","cifar10"),"Unexpected dataset")
        version=a.audit.SPEC[name][0]
        rel=Path("processed")/name/version
        a.audit.verify(source/rel,name,version)
        manifest=json.loads((REPO/"datasets"/name/"manifests"/("processed-"+version+".json")).read_bytes())
        for item in manifest["files"]:
            file=rel/item["path"]
            stage(source/file,ROOT/file,item["sha256"])
        a.audit.verify(ROOT/rel,name,version)
        ids=[]
        for part in ("train","development"):
            x,y,i,mask=a.load_split(ROOT,folder/lock["file"],lock["sha256"],part)
            check(np.isfinite(x).all() and np.array_equal(np.unique(y),np.arange(10)),part)
            ids.append(i)
            print(name,part,x.shape,"flags",int(mask.sum()))
            del x
        pool=np.concatenate(ids)
        check(np.array_equal(np.sort(pool),np.arange(len(pool))),"Membership")
    print("PASS PC02 local cache, both adapters, reference archives and CUDA. No training performed.")


if __name__=="__main__":
    main()
