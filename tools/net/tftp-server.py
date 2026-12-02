#!/usr/bin/env python3
"""Robust read-only TFTP server (RFC1350, octet).
Each transfer gets its own ephemeral socket (correct TFTP behavior).
Usage: sudo python3 tftp-server.py [serve_dir]"""
import os, socket, struct, sys

DIR = sys.argv[1] if len(sys.argv) > 1 else "tftp"
os.makedirs(DIR, exist_ok=True)

def serve_file(fname, addr, listen_sock):
    path = os.path.join(DIR, os.path.basename(fname))
    try:
        with open(path, "rb") as f:
            payload = f.read()
    except OSError as e:
        listen_sock.sendto(struct.pack("!HH", 5, 1) + str(e).encode() + b"\x00", addr)
        return
    # new ephemeral socket for this transfer
    tsock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    tsock.settimeout(5)
    tsock.bind(("", 0))  # ephemeral port; client ACKs go here
    print(f"serving {fname} ({len(payload)} bytes) to {addr}", flush=True)
    blk = 1
    total = len(payload)
    for off in range(0, total + 1, 512):
        chunk = payload[off:off + 512]
        pkt = struct.pack("!HH", 3, blk) + chunk
        ok = False
        for _ in range(8):
            tsock.sendto(pkt, addr)
            try:
                resp, _ = tsock.recvfrom(2048)
            except socket.timeout:
                continue
            if resp[:2] == b"\x00\x04" and struct.unpack("!H", resp[2:4])[0] == blk:
                ok = True
                break
        if not ok:
            print(f"giving up at block {blk}", flush=True)
            tsock.close()
            return
        blk = (blk % 65535) + 1
        if len(chunk) < 512:
            break
    print(f"done: sent {total} bytes to {addr}", flush=True)
    tsock.close()

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", 69))
print(f"TFTP server on :69 serving {DIR}", flush=True)
while True:
    data, addr = sock.recvfrom(2048)
    if data[:2] != b"\x00\x01":  # RRQ only
        continue
    parts = data[2:].split(b"\x00")
    fname = parts[0].decode(errors="replace")
    print(f"RRQ {fname} from {addr}", flush=True)
    serve_file(fname, addr, sock)
