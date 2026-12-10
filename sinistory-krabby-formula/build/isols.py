# List files in an ISO9660 image over HTTP range requests: name, start byte, size
import sys, struct, urllib.request
url = sys.argv[1]
def rd(off, n):
    req = urllib.request.Request(url, headers={'Range': f'bytes={off}-{off+n-1}'})
    return urllib.request.urlopen(req).read()
pvd = rd(16*2048, 2048)
assert pvd[1:6] == b'CD001', pvd[:8]
root = pvd[156:156+34]
def entries(lba, size):
    data = rd(lba*2048, size); i = 0
    while i < len(data):
        L = data[i]
        if L == 0:
            i = (i//2048+1)*2048; continue
        rec = data[i:i+L]
        ext = struct.unpack('<I', rec[2:6])[0]; sz = struct.unpack('<I', rec[10:14])[0]
        flags = rec[25]; nl = rec[32]; name = rec[33:33+nl]
        yield name, ext, sz, flags
        i += L
for name, ext, sz, fl in entries(struct.unpack('<I', root[2:6])[0], struct.unpack('<I', root[10:14])[0]):
    if name == b'VIDEO_TS' and fl & 2:
        for n2, e2, s2, f2 in entries(ext, sz):
            if n2 not in (b'\x00', b'\x01'):
                print(n2.decode(errors='replace'), e2*2048, s2)
