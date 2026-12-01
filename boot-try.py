#!/usr/bin/env python3
"""Send a CFE command with inter-char delay, verify echo, retry until clean,
then listen and log. Usage: boot-try.py <seconds> <logfile> <command...>"""
import os, sys, time, termios, select, fcntl, re

PORT = "/dev/ttyUSB0"
dur = int(sys.argv[1])
logf = sys.argv[2]
cmd = " ".join(sys.argv[3:])

fd = os.open(PORT, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
a = termios.tcgetattr(fd)
a[0] = a[1] = a[3] = 0
a[2] = termios.B115200 | termios.CS8 | termios.CLOCAL | termios.CREAD
a[4] = a[5] = termios.B115200
termios.tcsetattr(fd, termios.TCSANOW, a)
fcntl.fcntl(fd, fcntl.F_SETFL, fcntl.fcntl(fd, fcntl.F_GETFL) & ~os.O_NONBLOCK)
log = open(logf, "wb")

def drain(t):
    out = b""
    t0 = time.time(); s = fd
    while time.time() - t0 < t:
        r, _, _ = select.select([fd], [], [], 0.2)
        if r:
            try:
                d = os.read(fd, 65536)
            except OSError:
                d = b""
            if d:
                out += d; log.write(d); log.flush()
    return out

clean = re.compile(rb"[\x00-\x08\x0b-\x1f\x7f-\xff]")
def visible(b):
    return clean.sub(b"", b.replace(b"\r\n", b"\n"))

# sync prompt
for attempt in range(10):
    os.write(fd, b"\r\n")
    d = drain(1.0)
    if b"CFE>" in d:
        break

ok = False
pat = re.compile(rb"\x1b\[[0-9]*[A-Za-z]")
def visible(b):
    b = pat.sub(b"", b)
    return bytes(c for c in b if c in b"0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ:/.-_=")

# sync prompt
for attempt in range(10):
    os.write(fd, b"\r\n")
    d = drain(1.0)
    if b"CFE>" in d:
        break

for attempt in range(8):
    drain(0.5)
    for ch in cmd.encode():
        os.write(fd, bytes([ch]))
        time.sleep(0.01)
    os.write(fd, b"\r\n")
    d = drain(4.0)
    v = visible(d)
    if cmd.encode() in v:
        ok = True
        break
    print(f"[try {attempt}] echo mismatch, retrying", flush=True)

print(f"[boot-try] command accepted: {ok}, listening {dur}s", flush=True)
t0 = time.time()
while time.time() - t0 < dur:
    r, _, _ = select.select([fd], [], [], 0.3)
    if r:
        try:
            d = os.read(fd, 65536)
        except OSError:
            continue
        if d:
            log.write(d); log.flush()
log.close(); os.close(fd)
