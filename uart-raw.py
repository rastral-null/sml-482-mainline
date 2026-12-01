#!/usr/bin/env python3
"""Raw termios UART console (pyserial-free): send commands, capture replies."""
import os, sys, time, termios, select, fcntl

PORT = "/dev/ttyUSB0"
LOG = "/var/home/vitaliy/sml-482-mainline/shell-recon.log"
wait = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0
cmds = sys.argv[2:]

fd = os.open(PORT, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
attrs = termios.tcgetattr(fd)
attrs[0] = attrs[1] = attrs[3] = 0          # iflag, oflag, lflag = raw
attrs[2] = termios.B115200 | termios.CS8 | termios.CLOCAL | termios.CREAD
attrs[4] = attrs[5] = termios.B115200       # ispeed, ospeed
termios.tcsetattr(fd, termios.TCSANOW, attrs)
fl = fcntl.fcntl(fd, fcntl.F_GETFL)
fcntl.fcntl(fd, fcntl.F_SETFL, fl & ~os.O_NONBLOCK)
log = open(LOG, "ab")

def pump(seconds):
    t0 = time.time()
    out = b""
    while time.time() - t0 < seconds:
        r, _, _ = select.select([fd], [], [], 0.3)
        if r:
            d = os.read(fd, 65536)
            if d:
                out += d
                log.write(d); log.flush()
                sys.stdout.write(d.decode("utf-8", "replace")); sys.stdout.flush()
    return out

for cmd in cmds:
    log.write(f"\n>>> {cmd}\n".encode()); log.flush()
    print(f"\n>>> {cmd}")
    os.write(fd, (cmd + "\r\n").encode())
    pump(wait)

log.close(); os.close(fd)
print("\n[done]")
