#!/usr/bin/env python3
"""Boot from flash via CFE and capture the full Linux boot log.
Usage: uart-boot.py <seconds> <logfile> <cfe boot command...>"""
import sys, time, serial

PORT = "/dev/ttyUSB0"
dur = int(sys.argv[1])
logf = sys.argv[2]
cmd = " ".join(sys.argv[3:]) or "boot -z -elf flash0.ro_kernel"

ser = serial.Serial(PORT, 115200, timeout=0.5)
ser.reset_input_buffer()
ser.write(cmd.encode() + b"\r\n")
log = open(logf, "wb")
log.write(f"=== BOOT CMD: {cmd} @ {time.strftime('%H:%M:%S')} ===\n".encode())
t0 = time.time()
while time.time() - t0 < dur:
    data = ser.read(4096)
    if data:
        log.write(data); log.flush()
log.close(); ser.close()
print(f"[done] {dur}s captured -> {logf}")
