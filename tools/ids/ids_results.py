"""One file with every IDS result, like img-results.zip for the images. Reads result files only, trains nothing.

  python ids_results.py [--e6 FOLDER] [--out FOLDER]

Runs the five IDS readers one after the other, then packs what they wrote into ids-results.zip. It can be stopped and continued:
runs that were read before are not read again, except the 400 runs of the last two readers. Inside the zip:
  ids-summary.txt, ids-values.csv, ids-contrasts.csv     main and boosted runs (ids_analysis.py)
  ids-runs.csv, ids-curves.csv, ids-classes.csv          clients, time course, classes (ids_deep.py)
  ids-rows.csv, ids-clients.csv, ids-rounds.csv          who owns which rows, honest clients, every round (ids_clients.py)
  ids-dcfl.txt, ids-dcfl-*.csv                           DC-FL without validation (ids_dcfl.py)
  ids-http.txt, ids-http-*.csv                           HTTPFlood to Benign (ids_http.py)
  ids-contents.txt                                       number of runs in each part
The zip is written only when every part is complete.
"""
import argparse
import contextlib
import csv
import re
import sys
import time
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import ids_analysis
import ids_clients
import ids_dcfl
import ids_deep
import ids_http

KEY = ('dataset', 'seed', 'condition', 'method', 'cell')
# reader, files, file that is counted, runs expected. Main grid 1,920 + boosted 160 - 12 collapsed = 2,068;
# DC-FL without and with validation 160 - 2 collapsed; HTTPFlood 160 + 80 clean.
PARTS = [('Main and boosted runs', ids_analysis, ('ids-summary.txt', 'ids-values.csv', 'ids-contrasts.csv'), 'ids-values.csv', 2068),
         ('Clients, time course, classes', ids_deep, ('ids-runs.csv', 'ids-curves.csv', 'ids-classes.csv'), 'ids-runs.csv', 2068),
         ('Every client and every round', ids_clients, ('ids-rows.csv', 'ids-clients.csv', 'ids-rounds.csv'), 'ids-clients.csv', 2068),
         ('DC-FL without validation', ids_dcfl, ('ids-dcfl.txt', 'ids-dcfl-curves.csv', 'ids-dcfl-classes.csv', 'ids-dcfl-decisions.csv'), 'ids-dcfl-curves.csv', 158),
         ('HTTPFlood to Benign', ids_http, ('ids-http.txt', 'ids-http-values.csv', 'ids-http-classes.csv', 'ids-http-curves.csv'), 'ids-http-values.csv', 240)]


class Progress:
    """Shows only the progress lines of a reader; its full tables are in the text files."""
    def __init__(self, screen):
        self.screen, self.rest = screen, ''

    def write(self, text):
        *lines, self.rest = (self.rest + text).split('\n')
        for line in lines:
            if re.match(r'\d+ of \d+ (runs|blocks)$|.* seed \d+ read$|MISSING|COLLAPSED, but|NAME NOT', line):
                self.screen.write(f'   {line}\n')

    def flush(self):
        self.screen.flush()


def count(path):
    with path.open(newline='', encoding='utf-8') as f:
        return len({tuple(r[k] for k in KEY) for r in csv.DictReader(f)})


def main(argv=None, parts=PARTS):
    p = argparse.ArgumentParser()
    p.add_argument('--e6', type=Path, default=Path.home() / 'OneDrive - UWE Bristol/PhD/MHFL-Security/E6-IDS')
    p.add_argument('--out', type=Path, default=Path.home() / 'MHFL-IDS-ANALYSIS')
    args = p.parse_args(argv)
    if not args.e6.is_dir():
        raise SystemExit(f'Folder not found: {args.e6}. Give the E6-IDS folder with --e6')
    args.out.mkdir(parents=True, exist_ok=True)
    contents, names, wrong = [], [], 0
    for n, (title, reader, files, counted, want) in enumerate(parts, 1):
        print(f'{n} of {len(parts)}  {title}', flush=True)
        start = time.time()
        with contextlib.redirect_stdout(Progress(sys.stdout)):
            reader.main(['--e6', str(args.e6), '--out', str(args.out)])
        old = [f for f in files if (args.out / f).stat().st_mtime < start - 5 and f != 'ids-values.csv']   # ids-values.csv only grows
        if old:
            raise SystemExit(f'Not written again: {old}')
        got = count(args.out / counted)
        wrong += got != want
        contents.append(f"{title}: {got} of {want} runs{'' if got == want else '   <-- NOT COMPLETE'}")
        names += files
    page = '\n'.join(contents) + '\n'
    print('\n' + page)
    if wrong:
        print('Not packed. OneDrive has probably not finished syncing. Run the same command again later.')
        return 1
    target, tmp = args.out / 'ids-results.zip', args.out / 'ids-results.partial'
    with ZipFile(tmp, 'w', ZIP_DEFLATED) as z:
        z.writestr('ids-contents.txt', page)
        for name in names:
            z.write(args.out / name, name)
    tmp.replace(target)
    print('Send me this file:', target, f'({target.stat().st_size / 1e6:.0f} MB)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
