#!/usr/bin/env python3
"""Minimal read-only TFTP server (RFC1350, octet). Run as root for port 69.
Usage: sudo python3 tftp-server.py [serve_dir]"""
import os, socket, struct, sys

DIR = sys.argv[1] if len(sys.argv) > 1 else "/var/home/vitaliy/sml-482-mainline/tftp"
os.makedirs(DIR, exist_ok=True)

def worker(data, addr):
    if data[:2] != b"\x00\x01":
        return
    parts = data[2:].split(b"\x00")
    fname = parts[0].decode(errors="replace")
    mode = (parts[1].decode(errors="replace").lower() if len(parts) > 1 else "octet")
    path = os.path.join(DIR, os.path.basename(fname))
    print(f"RRQ {fname} ({mode}) from {addr}", flush=True)
    try:
        with open(path, "rb") as f:
            payload = f.read()
    except OSError as e:
        sock.sendto(struct.pack("!H", 5) + struct.pack("!H", 1) + str(e).encode() + b"\x00", addr)
        return
    blk = 1
    for off in range(0, len(payload) + 1, 512):
        chunk = payload[off:off + 512]
        pkt = struct.pack("!HH", 3, blk) + chunk
        for _ in range(10):
            sock.sendto(pkt, addr)
            try:
                resp, _ = sock.recvfrom(2048)
            except socket.timeout:
                continue
            if resp[:2] == b"\x00\x04" and struct.unpack("!H", resp[2:4])[0] == blk:
                break
        else:
            print("giving up", flush=True)
            return
        blk = (blk % 65535) + 1
        if len(chunk) < 512:
            break
    print(f"sent {len(payload)} bytes to {addr}", flush=True)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(3)
sock.bind(("0.0.0.0", 69))
print(f"TFTP server on :69 serving {DIR}", flush=True)
while True:
    try:
        data, addr = sock.recvfrom(2048)
    except socket.timeout:
        continue
    worker(data, addr)
