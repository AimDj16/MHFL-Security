"""Sequential PC02-only audit. A missing HM archive leaves HSM available."""
from pathlib import Path
import sys
import csv
import frozen_rolex as audit
import rolex_transfer as transfer


def find_parent(results,cloud):
    for folder in (results/'FedRolex-imports-v1',results,cloud/'parents'):
        z = folder/'Images192-v1-PC04.zip'
        if z.is_file() and z.with_suffix('.zip.sha256').is_file():
            return z


def show(results,suffix):
    path = results/f'RolexBN-v1-{suffix}'/'summary.csv'
    with path.open(newline='',encoding='utf8') as stream:
        rows = list(csv.DictReader(stream))
    audit.check(len(rows)==72,'Incomplete summary')
    print('Dataset mode seed width | mean F1 (%) | phase SD (pp) | BN disjoint / expanded mean absolute differences (pp)')
    for row in rows:
        if row['scope']!='primary' or row['arm']!=audit.ARMS[0]:
            continue
        keys = ('dataset','mode','seed','width')
        key = tuple(row[k] for k in keys)
        matched = {v['arm']:float(v['mean_abs_bn_pp']) for v in rows
                   if v['scope']=='primary' and tuple(v[k] for k in keys)==key}
        print(*key,'|',round(float(row['mean_pct']),3),'|',round(float(row['sd_pp']),3),
              '|',*(round(matched[a],3) for a in audit.ARMS[1:]))


def main():
    audit.check(transfer.identify()=='PC02','PC02 only')
    results = Path.home()/'MHFL-results'
    cloud = Path.home()/'OneDrive - UWE Bristol'/'MHFL-Transfer'/'FedRolex-192-v1'
    print('HSM: local PC02 parent',flush=True)
    audit.main()
    show(results,'PC02')
    z = find_parent(results,cloud)
    if not z:
        print('HM PENDING: full Images192-v1-PC04.zip and sidecar absent. Repeat after transfer.')
        return
    transfer.transfer(z,results/'FedRolex-imports-v1',transfer.HASH['PC04'])
    print('HM: verified PC04 parent on PC02',flush=True)
    audit.main(pc04_on_pc02=True)
    show(results,'PC04-on-PC02')


if __name__=='__main__':
    main()
