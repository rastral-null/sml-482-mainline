## Identity
- SoC: **Broadcom** (bmips4380) — confidence high, 2 marker group(s)
  - evidence: `[ 0.000000] CPU0 revision is: 0002a064 (Broadcom BMIPS4380)`
  - evidence: `CFE>`
- Architecture: mips
- Board model: SmartLabs SML-482 HD Base
- Bootloader: CFE (Broadcom)
- Console prompts seen: CFE>
- Kernel: `Could not load /vmlinux: I/O errogain with '-prog_seg: 0x80024 ss: 0x8139b47ntrytarn 7.3.1 (vibx) (mipsellinux-gnu- (toolchains.bootlin.com 2026.08-1) 15.3.0, GNU ld (GNU Binutils) 2.45.1) #1 SMP Sun Nov 1 22:09:17 +07 …`
- DRAM: ≈ 512.00 MiB (zone ranges, 262144k highmem)
- Cmdline: `earlycon`

## Storage
- Controllers: MMC/SDHCI, NAND

## Peripherals seen in the stock kernel log
- USB (5 hits): `00] ehci-platform 10480CI Host Contusb: new USered, assiger 2`
- eMMC/SD (1 hits): `0] sdhci-br000.sdhci: eL: invalid rl)`
- NAND (1 hits): `0] jffs2: v(NAND) © 2d Hat, Inc.`
- Ethernet (1 hits): `[ 0.460000] unimac-mdio .-19: BroadcDIO bus`
- PMIC/regulators (1 hits): `[ faux_driver Direct firmor regulator with error 604000] cfg8d to load re`

## Mainline plan
- Target: Broadcom / bmips4380 (high)
- DTS location: `arch/mips/boot/dts/broadcom/`
- Start from: `bcm4380.dtsi / bcm<NNNN>_<board>.dts` + the closest sibling board DTS
- Defconfig: CONFIG_BMIPS_GENERIC
- Console: CONFIG_SERIAL_8250=y, CONFIG_SERIAL_8250_CONSOLE=y
- UART compatible: `brcm,bcm4380-uart (verify against the stock DT)`
- Binding doc: `Documentation/devicetree/bindings/arm/bcm/`
- Note: CFE-based routers: check whether the CFE passes a DT or expects a board file
- Compatible string candidates: `brcm,smartlabs-sml-482-hd-base`

## Readiness checklist
- [x] SoC family identified — Broadcom (bmips4380), confidence high
- [x] Boot chain / bootloader known — CFE (Broadcom)
- [ ] Console UART + baud — unknown
- [x] DRAM size/layout — ≈ 512.00 MiB (zone ranges, 262144k highmem)
- [x] Storage and boot source — MMC/SDHCI/NAND
- [ ] DT compatible strings — not in log — dump stock DTB
- [x] Mainline kernel entry points — arch/mips/boot/dts/broadcom/
- [x] Peripherals mapped from kernel log — USB, eMMC/SD, NAND, Ethernet, PMIC/regulators

## Next steps
1. Start from arch/mips/boot/dts/broadcom/ and copy the closest bcm<NNNN>.dtsi / bcm<NNNN>_<board>.dts sibling board as the base.
2. Find the console setup: grep the captured log for "console=" or "/chosen/stdout-path"; the bring-up DTS must keep that UART enabled.
3. No DT compatible strings in this log. Dump the stock DT (dtc -I dtb -O dts) or read /proc/device-tree once you have a shell, then reuse the vendor strings.
4. Vendor boot chain detected: check whether mainline U-Boot supports this SoC before touching the flash layout.
5. Draft DTS: write the stub to arch/mips/boot/dts/broadcom/, then "make ARCH=mips dtbs" and boot it via the vendor bootloader first.
6. Keep the raw UART log: it is the before/after evidence for the commit message and for regressions.
