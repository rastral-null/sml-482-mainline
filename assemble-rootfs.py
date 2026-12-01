#!/usr/bin/env python3
"""Assemble Debian mipsel rootfs from debootstrap-downloaded .debs.
No root needed: tar --no-same-owner, /dev comes from devtmpfs on target."""
import os, glob, subprocess, gzip, sys

SRC = "/var/home/vitaliy/sml-482-mainline/debian-mipsel-buster"
DST = "/var/home/vitaliy/sml-482-mainline/debian-rootfs"
DEBS = sorted(glob.glob(SRC + "/var/cache/apt/archives/*.deb"))

os.makedirs(DST, exist_ok=True)
status = ["Package: debian-rootfs-meta\nStatus: install ok installed\n"]
done = failed = 0

for deb in DEBS:
    pkg = subprocess.run(["dpkg-deb", "-f", deb, "Package", "Version",
                          "Architecture", "Depends", "Pre-Depends",
                          "Maintainer", "Description"],
                         capture_output=True, text=True).stdout
    r = subprocess.run(f"dpkg-deb --fsys-tarfile '{deb}' | tar -x --no-same-owner"
                       f" --exclude='./dev' -C '{DST}' -f -",
                       shell=True, capture_output=True, text=True)
    if r.returncode != 0:
        failed += 1
        print(f"[FAIL] {os.path.basename(deb)}: {r.stderr[:200]}")
        continue
    entry = pkg.rstrip("\n").split("\n\n")[0]
    status.append(f"Package: {entry}\nStatus: install ok unpacked\n\n"
                  if "Description" not in entry else
                  entry + "\nStatus: install ok unpacked\n\n")
    done += 1

with open(DST + "/var/lib/dpkg/status", "w") as f:
    f.writelines(status)
print(f"[done] extracted {done}, failed {failed}")
