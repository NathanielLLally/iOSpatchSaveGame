import struct, sys

data = open(sys.argv[1], 'rb').read()
value = int(sys.argv[2])

for fmt, name in (('>d', 'double'), ('>i', 'int32'), ('>f', 'float')):
    needle = struct.pack(fmt, value)
    pos = data.find(needle)
    while pos != -1:
        print(f'{name} at offset {pos:#x}')
        pos = data.find(needle, pos + 1)
