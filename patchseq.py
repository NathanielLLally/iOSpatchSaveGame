#!/usr/bin/env python3
"""Replace a sequence of numbers in place. Needs findseq.py in the same folder."""
import argparse, os, shutil, struct, sys, time
from findseq import TYPES, number, encode, find

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('file')
p.add_argument('--old', nargs='+', type=number, required=True)
p.add_argument('--new', nargs='+', type=number, required=True)
p.add_argument('--gap', type=int, default=0)
p.add_argument('--type', choices=TYPES)
p.add_argument('--offset', type=lambda s: int(s, 0), help='offset of first value')
a = p.parse_args()

if len(a.old) != len(a.new):
    sys.exit('--old and --new need the same number of values')

with open(a.file, 'rb') as f:
    data = bytearray(f.read())

hits = [h for h in find(bytes(data), a.old, a.gap, [a.type] if a.type else TYPES)
        if a.offset is None or h[1][0] == a.offset]
if len(hits) != 1:
    for name, offs in hits:
        print(name, [hex(o) for o in offs])
    sys.exit(f'{len(hits)} matches, need exactly 1 (try --type or --offset). Nothing changed.')

name, offs = hits[0]
encoded = [encode(TYPES[name], v) for v in a.new]
if None in encoded:
    sys.exit(f'a new value does not fit in {name}. Nothing changed.')

saved = os.path.expanduser(f'~/{os.path.basename(a.file)}.{time.time_ns()}.bak')
shutil.copy2(a.file, saved)
for off, raw in zip(offs, encoded):
    data[off:off + len(raw)] = raw
with open(a.file, 'wb') as f:
    f.write(data)
print(f'patched {len(offs)} {name} value(s); original saved to {saved}')
