#!/usr/bin/env python3
"""UART probe for SML-482 (BCM7230): listen and periodically send CR to
coax a prompt out of CFE / vendor console. Logs everything."""
import sys, time, serial

PORT = "/dev/ttyUSB0"
BAUD = 115200
DUR = int(sys.argv[1]) if len(sys.argv) > 1 else 45
LOG = "/var/home/vitaliy/sml-482-mainline/uart-capture.log"

ser = serial.Serial(PORT, BAUD, timeout=0.5)
print(f"[probe] opened {PORT} @ {BAUD}, listening {DUR}s, CR every 2.5s")
log = open(LOG, "wb")
t0 = time.time()
last_cr = 0.0
while time.time() - t0 < DUR:
    if time.time() - last_cr >= 2.5:
        ser.write(b"\r\n")
        last_cr = time.time()
    data = ser.read(4096)
    if data:
        log.write(data)
        log.flush()
        sys.stdout.write(data.decode("utf-8", "replace"))
        sys.stdout.flush()
log.close()
ser.close()
print(f"\n[probe] done, log: {LOG}")
