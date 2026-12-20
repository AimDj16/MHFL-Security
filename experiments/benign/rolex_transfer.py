"""Copy verified FedRolex evidence, never replace existing files or launch training."""
import argparse
import hashlib
from pathlib import Path
import platform
import shutil
import time
import uuid

PAIRS = {'PC05':'PC04','PC07':'PC02'}
HOST = {'PC04':'STU-CZC623738T','PC05':'STU-CZC623737Z',
        'PC02':'STU-CZC623738D','PC07':'STU-CZC623738R'}
HASH = {
    'PC02':'be1ebb0f2200ec94fdf2c77af1139042e4f063a1413ad9deac85de6996011e1b',
    'PC04':'260bebc12acf9cf1c97f5ae1801ccfa033a14eee5ca6ebbfcd16eab2b1c5d409'}


def identify():
    return {host:pc for pc,host in HOST.items()}[platform.node().upper()]


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def publish(tmp,dest):
    # Windows rename refuses to overwrite. Use an exclusive link for POSIX tests.
    if platform.system()=='Windows':
        tmp.rename(dest)
    else:
        dest.hardlink_to(tmp)
        tmp.unlink()


def transfer(src,folder,pin):
    side = src.with_suffix('.zip.sha256')
    if side.read_text(encoding='ascii').strip().lower()!=pin or digest(src)!=pin:
        raise ValueError('Source hash mismatch: '+str(src))
    folder.mkdir(exist_ok=True,parents=True)
    for path in (src,side):
        dest = folder/path.name
        def valid(q):
            return digest(q)==pin if path==src else q.read_text(encoding='ascii').strip().lower()==pin
        if not dest.exists():
            tmp = folder/(uuid.uuid4().hex+'.partial')
            with path.open('rb') as inp,tmp.open('xb') as out:
                shutil.copyfileobj(inp,out,4*1024**2)
            if not valid(tmp):
                raise ValueError('Staging failed: '+str(tmp))
            publish(tmp,dest)
        if not valid(dest):
            raise ValueError('Destination conflict: '+str(dest))
    print('PASS verified copy',folder/src.name,pin,flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=['export','import','return'])
    action = parser.parse_args().action
    pc = identify()
    home = Path.home()
    results = home/'MHFL-results'
    cloud = home/'OneDrive - UWE Bristol'/'MHFL-Transfer'
    if not cloud.is_dir():
        raise FileNotFoundError(cloud)
    stage = cloud/'FedRolex-192-v1'
    if action=='export':
        transfer(results/f'Images192-v1-{pc}.zip',stage/'parents',HASH[pc])
        return
    origin = PAIRS[pc]
    if action=='return':
        path = results/f'RolexBN-v1-{origin}-on-{pc}.zip'
        pin = path.with_suffix('.zip.sha256').read_text().strip().lower()
        transfer(path,stage/'audits',pin)
        return
    path = stage/'parents'/f'Images192-v1-{origin}.zip'
    print('Waiting for ZIP and checksum',path,flush=True)
    for _ in range(180):
        if path.is_file() and path.with_suffix('.zip.sha256').is_file():
            transfer(path,results/'FedRolex-imports-v1',HASH[origin])
            return
        time.sleep(10)
    raise TimeoutError('OneDrive sync pending. Rerun after both files have synced.')


if __name__=='__main__':
    main()
