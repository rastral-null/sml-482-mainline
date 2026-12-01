import socket, time, binascii
s = socket.create_connection(('192.168.0.200', 23), timeout=5)
need = 21953 * 2
def drain(t=1.5):
    b = b''; t0 = time.time(); s.settimeout(2)
    while time.time() - t0 < t:
        try:
            d = s.recv(65536)
            if not d: break
            b += d
        except socket.timeout: break
    return b

drain(2)
s.sendall(b'\n'); drain(1.5)
s.sendall(b'stty -echo\n'); drain(1.5)
MARK = b'gqwxz_sync'
s.sendall(b'echo ' + MARK + b'\n')
sync = drain(3)
while MARK not in sync:
    sync += drain(2)
collected = bytearray(sync[sync.find(MARK)+len(MARK):])
s.sendall(b"hexdump -v -e '16/1 \"%02x\"' /tmp/genet.bin\n")
t0 = time.time(); s.settimeout(20)
while len(collected) < need and time.time() - t0 < 240:
    try:
        d = s.recv(65536)
        if not d: break
        collected.extend(d)
    except socket.timeout: break
s.close()
raw = bytes(collected)
open('/var/home/vitaliy/sml-482-mainline/dumps/vendor-raw.txt','wb').write(raw)
hexs = bytes(c for c in raw if c in b'0123456789abcdefABCDEF')[:need]
if len(hexs) % 2: hexs = hexs[:-1]
open('/var/home/vitaliy/sml-482-mainline/dumps/vendor-genet.bin','wb').write(binascii.unhexlify(hexs))
print('collected raw:', len(raw), 'hex chars:', len(hexs))
print('sample:', hexs[:64])
