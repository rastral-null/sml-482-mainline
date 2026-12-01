#!/usr/bin/env python3
"""Dump an MTD over telnet as hex text (pty-safe). Verify by md5 after.
Usage: hexdump-dump.py /dev/mtdX out.bin <size_bytes>"""
import socket, sys, time, binascii

HOST, PORT = "192.168.0.22", 23
dev, out, size = sys.argv[1], sys.argv[2], int(sys.argv[3])
need_hex = size * 2 if size else None

def idle_stop(buf, quiet=4.0):
    """for size=0: stop after `quiet` seconds without new data"""
    s.settimeout(quiet)
    try:
        while True:
            d = s.recv(262144)
            if not d: break
            buf.extend(d)
    except socket.timeout:
        pass

s = socket.create_connection((HOST, PORT), timeout=10)
def drain(t=1.5):
    b = b""; t0 = time.time(); s.settimeout(2)
    while time.time() - t0 < t:
        try:
            d = s.recv(262144)
            if not d: break
            b += d
        except socket.timeout: break
    return b
drain(2)
s.sendall(b"root\n"); drain(2)
s.sendall(b"stty -echo\n"); drain(1.5)
MARK = b"SYNCMARK_X9Z"
s.sendall(b"echo " + MARK + b"\n")
sync = drain(3)
while MARK not in sync:
    sync += drain(2)
# everything from now on is command output only
cmd = f"hexdump -v -e '16/1 \"%02x\"' {dev}\n"
s.sendall(cmd.encode())

hexbuf = bytearray()
t0 = time.time(); s.settimeout(15)
while (need_hex is None or len(hexbuf) < need_hex) and time.time() - t0 < 1800:
    try:
        d = s.recv(262144)
        if not d: break
        hexbuf.extend(d)
        if need_hex is None:
            idle_stop(hexbuf)
            break
    except socket.timeout:
        break
s.close()

# keep only hex chars
hx = bytes(c for c in hexbuf if c in b"0123456789abcdefABCDEF")[:need_hex]
data = binascii.unhexlify(hx)
open(out, "wb").write(data)
print(f"[hexdump] {dev}: got {len(data)}/{size} bytes -> {out}")
