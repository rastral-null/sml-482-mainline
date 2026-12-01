#!/usr/bin/env python3
"""Cold-boot autopilot: capture CFE + kernel, press '1' at the login menu,
then run recon commands and log the whole session."""
import sys, time, serial

PORT = "/dev/ttyUSB0"
LOG = "/var/home/vitaliy/sml-482-mainline/coldboot-recon.log"
RECON = ["uname -a", "cat /proc/cpuinfo | head -25", "cat /proc/iomem",
         "cat /proc/mtd", "ls /sys/firmware/ 2>/dev/null; ls /proc/device-tree 2>/dev/null | head",
         "dmesg | tail -40"]

ser = serial.Serial(PORT, 115200, timeout=0.5)
log = open(LOG, "wb")
buf = b""
t0 = time.time()
menu_done = False
recon_i = 0
cmd_sent_at = None
prompt_seen = False

def send(x):
    ser.write(x.encode() if isinstance(x, str) else x)

while time.time() - t0 < 300:
    d = ser.read(4096)
    now = time.time()
    if d:
        buf += d
        log.write(d); log.flush()
        if not menu_done and b"Press [01R]" in buf:
            time.sleep(0.5)
            send("1\r\n")
            menu_done = True
            buf = b""
        if not menu_done and b"login:" in buf:
            send("root\r\n")
            menu_done = True
            buf = b""
            time.sleep(2)
        # after each recon cmd, wait for shell prompt before next
        if menu_done and recon_i < len(RECON):
            if prompt_seen or b"#" in buf or b"~" in buf:
                if cmd_sent_at is None:
                    cmd = RECON[recon_i]
                    log.write(f"\n>>> {cmd}\n".encode()); log.flush()
                    send(cmd + "\r\n")
                    recon_i += 1
                    cmd_sent_at = now
                    buf = b""
            elif cmd_sent_at and now - cmd_sent_at > 10:
                cmd_sent_at = None  # assume done, allow next
        if b"# " in buf or b"$ " in buf:
            prompt_seen = True
log.close(); ser.close()
print(f"[autopilot] finished, menu_done={menu_done}, recon={recon_i}/{len(RECON)}")
