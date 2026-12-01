#!/bin/bash
D=/var/home/vitaliy/sml-482-mainline/dumps
S=/var/home/vitaliy/sml-482-mainline/hexdump-dump.py
dump() { echo "[$(date +%T)] $1 -> $2 ($3)"; python3 "$S" "$1" "$D/$2" "$3" || echo "FAIL $2"; }
dump /dev/mtd1 macadr.bin 65536
dump /dev/mtd2 nvram.bin 65536
dump /dev/mtd3 branding.bin 393216
dump /dev/mtd4 splash.bin 524288
dump /dev/mtd5 ro_kernel.bin 4194304
dump /dev/mtd6 env.bin 65536
dump /dev/mtd7 bsec.bin 2031616
dump /dev/mtd8 kernel.bin 8388608
dump /dev/mtd9 backup_kernel.bin 8388608
dump /proc/kallsyms kallsyms.bin 0
dump /dev/ubi0_0 rootfs.ubi 100691968
echo "[$(date +%T)] ALL DONE"
