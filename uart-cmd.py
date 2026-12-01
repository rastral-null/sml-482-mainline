#!/usr/bin/env python3
"""Send commands to CFE over UART and capture replies."""
import sys, time, serial

PORT = "/dev/ttyUSB0"
LOG = "/var/home/vitaliy/sml-482-mainline/uart-capture.log"
cmds = sys.argv[1:] or ["help"]
wait = 8

ser = serial.Serial(PORT, BAUD := 115200, timeout=0.5)
log = open(LOG, "ab")
log.write(f"\n===== session {time.strftime('%H:%M:%S')} =====\n".encode())

for cmd in cmds:
    log.write(f"\n--- CMD: {cmd} ---\n".encode())
    print(f"\n--- CMD: {cmd} ---")
    ser.write(cmd.encode() + b"\r\n")
    t0 = time.time()
    idle = 0.0
    while time.time() - t0 < wait:
        data = ser.read(4096)
        if data:
            log.write(data); log.flush()
            sys.stdout.write(data.decode("utf-8", "replace")); sys.stdout.flush()
    ser.write(b"\r\n")  # sync prompt
    time.sleep(1)
    ser.reset_input_buffer()

log.close(); ser.close()
print("\n[done]")
