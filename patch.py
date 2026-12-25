import glob, os, sqlite3, struct

root = glob.glob(os.path.expanduser('~/iosbackup/*/Manifest.db'))
assert len(root) == 1, root
root = os.path.dirname(root[0])

db = sqlite3.connect(os.path.join(root, 'Manifest.db'))
(fid,), = db.execute("""SELECT fileID FROM Files
    WHERE domain='AppDomain-com.antonskv.GalaxyGenome'
    AND relativePath LIKE '%/GG2_3.sol'""").fetchall()

path = os.path.join(root, fid[:2], fid)
data = open(path, 'rb').read()
old, new = struct.pack('>i', 185676647), struct.pack('>i', 2000000000)
assert data.count(old) == 1, 'value not found exactly once'
open(path, 'wb').write(data.replace(old, new))
print('patched', path)
