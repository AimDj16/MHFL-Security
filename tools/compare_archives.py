"""Read-only: compare ZIP archives member by member.

Usage:  python -B -E -s compare_archives.py FIRST.zip OTHER.zip [OTHER.zip ...]

Hashes every member of every archive and reports, for each OTHER archive, which members differ
from FIRST (and which are missing or extra). Nothing is extracted or written.
"""
import hashlib
import sys
from pathlib import Path
from zipfile import ZipFile


def member_hashes(path):
    out = {}
    with ZipFile(path) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            h = hashlib.sha256()
            with z.open(info) as f:
                for chunk in iter(lambda: f.read(1 << 20), b''):
                    h.update(chunk)
            out[info.filename] = h.hexdigest()
    return out


def compare(first, other):
    differ = sorted(n for n in first if n in other and first[n] != other[n])
    return dict(identical=sum(1 for n in first if n in other and first[n] == other[n]),
                differ=differ,
                missing=sorted(set(first) - set(other)),
                extra=sorted(set(other) - set(first)))


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    first = member_hashes(argv[0])
    print(f'{Path(argv[0]).name}: {len(first)} members')
    for path in argv[1:]:
        r = compare(first, member_hashes(path))
        print(f"{Path(path).name}: {r['identical']} identical, {len(r['differ'])} differ, "
              f"{len(r['missing'])} missing, {len(r['extra'])} extra")
        for label in ('differ', 'missing', 'extra'):
            for name in r[label][:20]:
                print(f'  {label}: {name}')


if __name__ == '__main__':
    main(sys.argv[1:])
