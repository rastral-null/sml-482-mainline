#!/usr/bin/env python3
"""Send break-ish (Ctrl-C) then a CFE command; print live reply."""
import sys, time, serial

PORT = "/dev/ttyUSB0"
cmd = sys.argv[1] if len(sys.argv) > 1 else ""
wait = int(sys.argv[2]) if len(sys.argv) > 2 else 10

ser = serial.Serial(PORT, 115200, timeout=0.5)
if cmd and cmd != "-":
    ser.write(b"\x03\x03\x03")   # Ctrl-C x3 to abort pending boot
    time.sleep(1)
    ser.reset_input_buffer()
    ser.write(cmd.encode() + b"\r\n")
t0 = time.time()
while time.time() - t0 < wait:
    d = ser.read(4096)
    if d:
        sys.stdout.write(d.decode("utf-8", "replace")); sys.stdout.flush()
ser.close()
