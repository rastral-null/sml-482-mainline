## Smartlabs 482 HD Base / Broadcom 7230 mainline

Mainline Linux port, Device Tree, and reverse-engineering notes for the SmartLabs SML-482 HD Base and other Broadcom BCM7230 / BMIPS4380 set-top boxes.

<img width="483" height="224" alt="image" src="https://github.com/user-attachments/assets/503e45b2-c471-439b-9ba0-c3c9c5a57224" />

Warning! This project is using AI code. If you don't like it, don't use it, please

## Repository layout

This repository is an **overlay** for the SML-482 mainline bring-up — it holds the
reverse-engineering notes, Device Tree sources, configs, and tooling, but *not* the
kernel tree itself.

| Path | Contents |
| :-- | :-- |
| `mainline-develop/` | DTS (`bcm7231.dtsi`, `sml-482.dts`), `sml482_defconfig`, the running `.config`, and the WIP patches (`patches/`) against vanilla |
| `NEXUS-ANALYSIS.md` | Classification of the proprietary `nexus.ko` (Broadcom "Nexus API") into ~30 subsystems |
| `tools/` | Bring-up / reverse-engineering scripts, grouped by purpose (`uart/`, `net/`, `dump/`, `rootfs/`, `vendor/`) |
| `mainline/` | Board DTS + defconfig fragment notes (`board.dts`, `defconfig.fragment`, `mainline-brief.md`) |
| `initramfs/` | Minimal first-boot initramfs (`init`, statically-linked `busybox`) + `initramfs.list` spec |

The actual kernel work lives in a **separate fork of `torvalds/linux`**:
[`rastral-null/sml482-linux`](https://github.com/rastral-null/sml482-linux) (branch
`sml-482`, based on the current `master`). Upstream-able patches are developed there as
commits and submitted to the kernel mailing lists.

## Hardware Specifications

| Component | Details |
| :--- | :--- |
| **SoC** | Broadcom BCM7230 (Dual-core BMIPS4380 @ 750 MHz) |
| **RAM** | 512 MiB DDR3 |
| **Storage** | 256 MiB NAND Flash |
| **Networking** | 10/100 Mbps Ethernet (RJ-45) + optional Wi-Fi module |
| **Ports** | HDMI 1.4a, USB 2.0 Host, TRRS AV / Analog Audio, IR Receiver |

## Similar STBs
Several other set-top boxes share the same **Broadcom BCM7230 / BCM7231** (`BMIPS4380`) SoC family and similar hardware architecture:

- **Eltex NV-300:** The closest hardware equivalent to the SML-482 (same BCM7230 platform, but equipped with 1 GiB of RAM instead of 512 MiB).
- **Eltex NV-102:** Another compact BCM7230-based STB with nearly identical core peripherals and memory layout.
- **AirTies AIR 7310T (BCM7231B2):** A closely related STB with a successful modern mainline port ([uplg/BCM7231B2](https://github.com/synthe-se/BCM7231B2) running Linux 7.3.x). It has full support for both 256 MiB RAM banks, Ethernet (`bcmgenet`), NAND (`brcmnand` + UBI), USB, and IR in headless mode, making it an invaluable reference for DTS and kernel configuration.
- **Nemo TV Box HD (ABOX42 M12):** Built on the sibling BCM7231 SoC with a very similar memory map and UART/BBS debug headers.

## Progress
The mainline 7.3.7 kernel now boots to an **interactive shell** over TFTP, using a
built-in initramfs, on the console `ttyS2`:

```text
CFE> boot -elf -nz -tftp 192.168.0.100:vmlinux
Loader:elf Filesys:tftp Dev:eth0 File:192.168.0.100:vmlinux Options:(null)
Loading: prog_seg: 0x80010000/21763568 bss: 0x814d15f0/363952 Entry address is 0x80e17464
Closing network.
Starting program at 0x80e17464

[    0.000000] Linux version 7.3.7 (vitaliy@toolbx) (...) #20 SMP
[    0.000000] CPU0 revision is: 0002a064 (Broadcom BMIPS4380)
[    0.000000] MIPS: machine is SmartLabs SML-482 HD Base
[    0.000000] earlycon: ns16550a0 MMIO32:0x10406980 (options '115200n8')
[    0.000000] Kernel command line: earlycon console=ttyS2,115200n8
[    0.108000] SMP: CPU1 is running
[    0.112000] smp: Brought up 1 node, 2 CPUs
[    0.512000] irq_bcm7038_l1: registered BCM7038 L1 intc (/rdb/interrupt-controller@411400, IRQs: 96)
[    0.520000] irq_bcm7120_l2: registered BCM7120 L2 intc (/rdb/interrupt-controller@406780, parent IRQ(s): 2)
[    0.532000] irq_brcmstb_l2: registered L2 intc (/rdb/interrupt-controller@403000, parent irq: 48)
[    0.544000] irq_brcmstb_l2: registered L2 intc (/rdb/interrupt-controller@411000, parent irq: 30)
[    0.660000] Serial: 8250/16550 driver, 4 ports, IRQ sharing disabled
[    0.672000] 10406900.serial: ttyS0 MMIO32:0x10406900 (irq = 64, base_baud = 5062500) is a 16550A
[    0.692000] 10406940.serial: ttyS1 MMIO32:0x10406940 (irq = 65, base_baud = 5062500) is a 16550A
[    0.716000] 10406980.serial: ttyS2 MMIO32:0x10406980 (irq = 66, base_baud = 5062500) is a 16550A
[    0.724000] printk: console [ttyS2] enabled
[    0.764000] bcmgenet 10430000.ethernet: GENET 2.9 EPHY: 0x00b0
[    0.764000] bcmgenet 10430000.ethernet: using random Ethernet MAC
[    0.808000] unimac-mdio unimac-mdio.-19: Broadcom UniMAC MDIO bus
[    0.808000] ehci-platform 10480300.usb: EHCI Host Controller
[    0.864000] ohci-platform 10480400.usb: Generic Platform OHCI controller
[    0.912000] mmc0: Hardware doesn't report any support voltages.
[    2.880000] clk: Disabling unused clocks
[    2.908000] Freeing unused kernel image (initmem) memory: 1980K
[    2.908000] Run /init as init process
==================================================
 SML-482 HD Base - mainline Linux first boot
==================================================
[init] kernel: Linux version 7.3.7 ...
[init] cmdline: earlycon console=ttyS2,115200n8
[init] memtotal: MemTotal:         235960 kB
[init] cpus: 2

=== /proc/interrupts ===
            CPU0       CPU1
   0:        120          0  MIPS                           0  smp_ipi0
   1:          0        106  MIPS                           1  smp_ipi1
   7:        420        747  MIPS                           7  timer
  66:         37          0  bcm7038-l1                    66  ttyS2
  68:          0          0  bcm7038-l1                    68  ehci_hcd:usb1
  69:          0          0  bcm7038-l1                    69  ehci_hcd:usb2
  70:          0          0  bcm7038-l1                    70  ohci_hcd:usb3
  71:          1          0  bcm7038-l1                    71  ohci_hcd:usb4

=== net devices ===
eth0  lo

[init] dropping to shell
/bin/sh: can't access tty; job control turned off
~ # echo HELLO_FROM_CLEAN_NO_WDT
HELLO_FROM_CLEAN_NO_WDT
~ #
```

Working so far:

- **SMP** — both BMIPS4380 cores online.
- **Serial console** on `ttyS2` (IRQ 66) with the correct UART IRQ chain
  (`upg_irq0_intc` gate → `periph_intc` L1 → MIPS). The earlier off-by-one IRQ
  (`ttyS2 = 67`) and the `irqpoll` workaround are gone.
- **Ethernet** (`bcmgenet`), **USB** (EHCI/OHCI), **SDHCI**, **NAND** (`brcmnand`)
  all probe.

## Mainline Kernel loading (or anything else)
To interrupt the default boot sequence and access the CFE bootloader prompt, connect to the onboard UART (`115200 8N1`) and spam `Ctrl+C` right after powering on the STB:

```text
BCM72300010
CFE initialized.
...
*** Automatic startup canceled via Ctrl-C ***
CFE>
```

From the `CFE>` prompt, boot a custom kernel over TFTP (the built-in initramfs is
self-contained, so no separate rootfs is needed):

```text
CFE> boot -elf -nz -tftp <server-ip>:vmlinux
```

> The CFE Ethernet/IP stack needs a few seconds to come up after a power-cycle; if the
> TFTP transfer fails with "File not found -18", wait ~6 s after the `CFE>` prompt before
> issuing `boot`.

## After kernel boot
Currently, the mainline kernel boots over TFTP and drops to a busybox shell from a
built-in initramfs. Next steps and ongoing tasks:

- **Ready-to-use image:** Build a pre-configured, bootable rootfs (NAND/UBI or USB) for easy deployment.
- **Reverse-Engineering (Stock Linux 3.10 & Broadcom Nexus API):** ~5% done. Nexus API revealed details about hardware blocks in this STB, such as hardware DRM, HDMI CEC, and a 3D accelerator (VideoCore IV — the same architecture as in the early Raspberry Pi, so 3D acceleration might work in the future).
- **Upstreaming to Mainline:** After reverse-engineering the Nexus API, the ultimate goal is to submit patches adding full support for Broadcom BCM7230/7231 and the SML-482 board directly to the vanilla Linux kernel, so it boots out-of-the-box without out-of-tree patches. This work is tracked in the [`sml482-linux`](https://github.com/rastral-null/sml482-linux) fork (branch `sml-482`), based on the current `torvalds/linux` `master`; the stable `7.3.x` tree is used for device bring-up/testing.

The main problem is the Nexus API itself, not booting the mainline kernel. It has too many abstraction layers and spaghetti code.

## Known Issues

- **Second RAM bank ignored (`256 MiB` of `512 MiB` usable):** The upper memory bank (`0x20000000`–`0x2fffffff`, 256 MiB) is currently ignored because `HIGHMEM` is not supported on this BMIPS4380 configuration (`This processor doesn't support highmem. 262144k highmem ignored`).
- **Missing `reserved-memory` node:** The Device Tree does not yet define a `reserved-memory` region (`No reserved-memory node in the DT`).
- **`AON_CTRL` mapping error:** Early boot logs show `error mapping AON_CTRL` during platform initialization.
- **Random Ethernet MAC address:** `bcmgenet` currently assigns a random MAC address on boot instead of reading the factory MAC from CFE / NVMEM.
- **`brcm-gisb-arb` IRQ index 2 missing:** `brcm-gisb-arb 10400000.gisb-arb: error -ENXIO: IRQ index 2 not found` — the gisb-arb node's third interrupt is not wired up yet.
- **Hardware watchdog left unbound:** The BCM7038 watchdog (register block at `0x4066a8`) is not described in the DTS. Enabling the `bcm7038-wdt` driver (with `CONFIG_WATCHDOG_HANDLE_BOOT_ENABLED=y`) hangs this SoC ~3 s after boot; CFE does not leave a running watchdog behind, so the driver is currently omitted until the hang is understood.
