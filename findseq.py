#!/usr/bin/env python3
"""Find a sequence of numbers stored in order (big-endian) in a file."""
import argparse, re, struct

TYPES = {'int32': '>i', 'uint32': '>I', 'double': '>d', 'float': '>f', 'int16': '>h',
         'uint16': '>H', 'int8': '>b', 'uint8': '>B'}

def number(s):
    try:
        return int(s)
    except ValueError:
        return float(s)

def encode(fmt, value):
    try:
        raw = struct.pack(fmt, value)
    except (struct.error, OverflowError):
        return None
    return raw if struct.unpack(fmt, raw)[0] == value else None

def find(data, values, gap=0, types=TYPES):
    """Yield (type, [offset of each value])."""
    seen = set()
    for name in types:
        needles = [encode(TYPES[name], v) for v in values]
        if None in needles:
            continue
        sep = b'.{0,%d}?' % gap
        pattern = sep.join(b'(' + re.escape(n) + b')' for n in needles)
        for m in re.finditer(b'(?=' + pattern + b')', data, re.DOTALL):
            offs = [m.start(i + 1) for i in range(len(values))]
            # int32 and uint32 encode small positive numbers identically
            key = (tuple(offs), tuple(needles))
            if key not in seen:
                seen.add(key)
                yield name, offs

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('file')
    p.add_argument('values', nargs='*', type=number)
    p.add_argument('--startsWith', nargs='+', type=number, help='sequence the run begins with')
    p.add_argument('-N', type=int, help='number of elements to return, including the start')
    p.add_argument('--type', choices=TYPES)
    p.add_argument('--gap', type=int, default=0, help='max bytes between searched values')
    a = p.parse_args()
    if a.values and a.startsWith:
        p.error('give either values or --startsWith, not both')
    values = a.startsWith or a.values
    if not values:
        p.error('give values or --startsWith')
    if a.N is not None and (not a.startsWith or a.N < len(values)):
        p.error('-N needs --startsWith and must be at least its length')
    with open(a.file, 'rb') as f:
        data = f.read()
    hits = list(find(data, values, a.gap, [a.type] if a.type else TYPES))
    for name, offs in hits:
        if a.N is None:
            print(f'{name}: ' + ', '.join(f'{v} @ {o:#x}' for v, o in zip(values, offs)))
            continue
        fmt = TYPES[name]
        size = struct.calcsize(fmt)
        found = [struct.unpack_from(fmt, data, o)[0] for o in offs]
        pos = offs[-1] + size
        while len(found) < a.N and pos + size <= len(data):
            found.append(struct.unpack_from(fmt, data, pos)[0])
            pos += size
        print(f'{name} @ {offs[0]:#x}: ' + ' '.join(map(str, found)))
    print(f'{len(hits)} match(es)')
