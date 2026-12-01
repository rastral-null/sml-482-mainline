#!/usr/bin/env python3
"""Dump an MTD device over the telnet root shell as a raw binary stream.
Usage: mtd-dump.py /dev/mtdX out.bin <size_bytes>"""
import socket, sys, time

HOST, PORT = "192.168.0.22", 23
dev, out, size = sys.argv[1], sys.argv[2], int(sys.argv[3])

s = socket.create_connection((HOST, PORT), timeout=10)
s.settimeout(2)

def drain(t=1.5):
    buf = b""
    t0 = time.time()
    while time.time() - t0 < t:
        try:
            d = s.recv(262144)
            if not d: break
            buf += d
        except socket.timeout:
            break
    return buf

drain(2)
s.sendall(b"root\n"); drain(2)
s.sendall(b"stty raw -echo -onlcr\n"); drain(1.5)
s.sendall(f"cat {dev}\n".encode())

data = bytearray()
t0 = time.time()
s.settimeout(10)
while len(data) < size and time.time() - t0 < 600:
    try:
        d = s.recv(262144)
        if not d:
            break
        data.extend(d)
    except socket.timeout:
        break
s.close()

raw = bytes(data[:size])
# undo possible telnet IAC doubling (0xFF 0xFF -> 0xFF)
undone = raw.replace(b"\xff\xff", b"\xff")
open(out, "wb").write(raw)
open(out + ".undone", "wb").write(undone)
print(f"[dump] {dev}: got {len(raw)} bytes -> {out}")
print(f"[dump] md5 raw   : use 'md5sum {out}'")
