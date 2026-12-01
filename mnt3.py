import socket, struct
msg = struct.pack('>IIIIII', 0x5678, 0, 2, 100005, 3, 1)
msg += struct.pack('>IIII', 0, 0, 0, 0)
path = b'/srv/nfs/gentoo'
p2 = (4 - len(path) % 4) % 4
msg += struct.pack('>I', len(path)) + path + b'\0'*p2
s = socket.create_connection(('192.168.0.100', 20048), timeout=8)
s.send(struct.pack('>I', len(msg) | 0x80000000) + msg)
hdr = s.recv(4)
ln = struct.unpack('>I', hdr)[0] & 0x7fffffff
r = b''
while len(r) < ln:
    c = s.recv(ln - len(r))
    if not c: break
    r += c
# xid(4) mtype(4) rstat(4) | verf: flavor(4) len(4) body(len) | accept_stat(4) ...
off = 12
flavor = struct.unpack('>I', r[off:off+4])[0]
vlen = struct.unpack('>I', r[off+4:off+8])[0]
off += 8 + vlen
accept = struct.unpack('>I', r[off:off+4])[0]
print('verf flavor:', flavor, 'len:', vlen, '| accept_stat:', accept)
body = r[off+4:]
errno = struct.unpack('>I', body[:4])[0]
print('mount errno:', errno, '(0=SUCCESS)')
if errno == 0:
    fhlen = struct.unpack('>I', body[4:8])[0]
    print('fh len:', fhlen, 'flavors:', body[8+fhlen:8+fhlen+16].hex()[:32])
