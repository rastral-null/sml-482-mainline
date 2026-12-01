import socket, struct, sys
proc = int(sys.argv[1]) if len(sys.argv) > 1 else 1
msg = struct.pack('>IIIIII', 0x5678, 0, 2, 100005, 3, proc)
msg += struct.pack('>IIII', 0, 0, 0, 0)   # cred = AUTH_NULL, verf = AUTH_NULL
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
# reply: xid, mtype, rstat, verf(8), accept_stat, body
accept = struct.unpack('>I', r[24:28])[0]
body = r[28:]
errno = struct.unpack('>I', body[:4])[0] if accept == 0 else None
print(f'accept={accept} errno={errno}' + (' SUCCESS' if errno == 0 else ''))
if errno == 0:
    fhlen = struct.unpack('>I', body[4:8])[0]
    print('filehandle len:', fhlen)
s.close()
