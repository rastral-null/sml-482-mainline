import socket, struct, sys
proc = int(sys.argv[1])
pad = (4 - len(b'/x')) % 4
msg = struct.pack('>IIIIII', 0x5678, 0, 2, 100005, 3, proc)
if proc == 1:
    path = b'/srv/nfs/gentoo'
    p2 = (4 - len(path) % 4) % 4
    msg += struct.pack('>I', len(path)) + path + b'\0'*p2
s = socket.create_connection(('192.168.0.100', 20048), timeout=8)
s.send(struct.pack('>I', len(msg) | 0x80000000) + msg)
try:
    hdr = s.recv(4)
    ln = struct.unpack('>I', hdr)[0] & 0x7fffffff
    r = b''
    while len(r) < ln:
        c = s.recv(ln - len(r))
        if not c: break
        r += c
    accept = struct.unpack('>I', r[16:20])[0]
    print(f'proc {proc}: reply {len(r)} bytes, accept {accept}')
except Exception as e:
    print(f'proc {proc}: {type(e).__name__}: {e}')
s.close()
