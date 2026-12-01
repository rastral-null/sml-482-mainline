#!/usr/bin/env python3
"""Termios-based boot listener: send CFE cmd, log N seconds.
Usage: uart-boot2.py <seconds> <logfile> <command...>"""
import os, sys, time, termios, select, fcntl

PORT = "/dev/ttyUSB0"
dur = int(sys.argv[1])
logf = sys.argv[2]
cmd = " ".join(sys.argv[3:])

fd = os.open(PORT, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
attrs = termios.tcgetattr(fd)
attrs[0] = attrs[1] = attrs[3] = 0
attrs[2] = termios.B115200 | termios.CS8 | termios.CLOCAL | termios.CREAD
attrs[4] = attrs[5] = termios.B115200
termios.tcsetattr(fd, termios.TCSANOW, attrs)
fcntl.fcntl(fd, fcntl.F_SETFL, fcntl.fcntl(fd, fcntl.F_GETFL) & ~os.O_NONBLOCK)
log = open(logf, "wb")
log.write(f"=== BOOT CMD: {cmd} @ {time.strftime('%H:%M:%S')} ===\n".encode())

if cmd:
    os.write(fd, (cmd + "\r\n").encode())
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
print(f"[done] -> {logf}")
