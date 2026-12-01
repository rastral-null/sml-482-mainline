import socket, struct
path = b'/srv/nfs/gentoo'
pad = (4 - len(path) % 4) % 4
msg = struct.pack('>IIIIII', 0x5678, 0, 2, 100005, 3, 1) + struct.pack('>I', len(path)) + path + b'\0'*pad
s = socket.create_connection(('192.168.0.100', 20048), timeout=5)
s.send(struct.pack('>I', len(msg) | 0x80000000) + msg)
hdr = s.recv(4)
ln = struct.unpack('>I', hdr)[0] & 0x7fffffff
r = b''
while len(r) < ln:
    c = s.recv(ln - len(r))
    if not c: break
    r += c
accept = struct.unpack('>I', r[16:20])[0]
errno = struct.unpack('>I', r[20:24])[0] if accept == 0 and len(r) >= 24 else None
print('TCP MNT:', 'accept', accept, 'errno', errno)
s.close()
