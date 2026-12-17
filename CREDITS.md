# Credits / 致谢

This work stands on the Nikon firmware research community.
本工作建立在前人的 Nikon 固件研究之上。

## D7500 / PTP research specifically used here

- **[JKWTCN/z72-qemu](https://github.com/JKWTCN/z72-qemu)** — Z7 II (C 1.70) PTP research.
  The semantics of **0x9520 / 0x9521** (service flag / service data block, low byte 0x11/0x22)
  and the 28-byte dispatch-record layout come from this repository's `research/z7ii/*.md`.
- **[noahengelking/nikon-d7500-firmware-notes](https://github.com/noahengelking/nikon-d7500-firmware-notes)** —
  independently confirmed the D7500 container, CRC-16/XMODEM and K8 on a real D7500 (C 1.12).
- **[iampaulc/nikon-d7500-firmware-tools](https://github.com/iampaulc/nikon-d7500-firmware-tools)** —
  Ghidra 12.2 decompilation of D7500 `b1450_112` (15,273 functions) + function index; the
  opcode classifier functions (`0x276AA6` …) were located from this decompilation.
- **libgphoto2 / gphoto2** (`camlibs/ptp2/ptp.h`, 2.5.34) — public names for 10 of the
  15 numeric vendor opcodes, and the `PTP_DPC_NIKON_*` vendor property names (57/216).

## Firmware container / tooling (earlier Nikon-EXPEED work)

- **Truman Kletka ([LuoStickmin](https://github.com/LuoStickmin))** —
  [Nikon-Expeed-4-and-5-firmware-tool](https://github.com/LuoStickmin/Nikon-Expeed-4-and-5-firmware-tool) and
  [D750-QEMU](https://github.com/LuoStickmin/D750-QEMU): the K8 method and solver, and the
  QEMU M0/M1 methodology.
- **[WonderLantern](https://github.com/WonderLantern)** —
  [nikon-fw-key-tool](https://github.com/WonderLantern/nikon-fw-key-tool) (legacy container
  description + XOR table recovery), [z7-qemu](https://github.com/WonderLantern/z7-qemu),
  [z9-qemu](https://github.com/WonderLantern/z9-qemu), [wonder-lantern-z30](https://github.com/WonderLantern/wonder-lantern-z30).
- **[new-Beginner](https://github.com/new-Beginner)** —
  [z62-qemu](https://github.com/new-Beginner/z62-qemu): firmware execution and ISP modelling reference.
- **Simeon Pilgrim** — 2011 write-up on decoding Nikon DSLR firmware (three-layer XOR, 16 MiB period).
- **CHDK** and **Magic Lantern** — methodology of loading code, hooking functions, never bricking a body.
- **Nikon Hacker** community — archives documenting years of Nikon firmware patching.

## Tools used

- **radare2** (pdc pseudo-decompiler), **Ghidra** (12.2), **Python / NumPy**,
  **ptpy** + **pyusb** + **libusb**, **Zadig** (driver switching)
- Earlier container/key work also used **QEMU / Unicorn / Capstone**

## Nikon

- D7500 firmware C 1.12 (official image) and the D7500 Command SDK / MAID3 Type0021 documents
  (obtained via the official SDK application flow). Only facts/conclusions are cited here;
  no Nikon document, firmware binary, or SDK binary is included in this repository.

## Correction policy

If a credit is missing or wrong, please open an issue. This repository exists to share
findings, not to claim them. / 如果致谢有遗漏或错误，请开 issue 指正。
