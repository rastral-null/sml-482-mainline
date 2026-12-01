#!/usr/bin/env python3
"""Robust telnet client for the SML-482 root shell.
Usage: telnet-run.py 'cmd1' 'cmd2' ...   (expects login prompt automatically)"""
import socket, sys, time, re

HOST, PORT = "192.168.0.22", 23

def connect():
    s = socket.create_connection((HOST, PORT), timeout=10)
    return s

def expect(s, patterns, timeout=15):
    buf = b""
    t0 = time.time()
    s.settimeout(1)
    while time.time() - t0 < timeout:
        try:
            d = s.recv(65536)
            if not d:
                break
            buf += d
        except socket.timeout:
            pass
        for p in patterns:
            if re.search(p, buf):
                return buf, p
    return buf, None

s = connect()
buf, _ = expect(s, [rb"login:", rb"# "], 15)
if b"login:" in buf:
    s.sendall(b"root\n")
    buf, _ = expect(s, [rb"Password:", rb"# "], 10)
    if b"Password:" in buf:
        s.sendall(b"\n")
        expect(s, [rb"# "], 10)

for cmd in sys.argv[1:]:
    s.sendall(cmd.encode() + b"\n")
    out, _ = expect(s, [rb"# "], 30)
    print(f"\n>>> {cmd}")
    # strip the echoed command line from output
    txt = out.decode("utf-8", "replace")
    print(txt)
s.close()
