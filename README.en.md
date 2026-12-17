# Nikon D7500 (EXPEED 5) — Firmware Static Analysis + USB/PTP Vendor Opcode Research

**English** | [中文](README.md)

> 2026-12-17 · read-only on-camera probing + Ghidra static decompilation ·
> **no firmware writing, no flashing, no camera writes**
> Everything here comes from: the official firmware image, official SDK docs,
> public upstream material, and read-only PTP probes.
>
> **Languages**: this is the English translation. 中文版：[README.md](README.md)

## TL;DR

Of the six previously-unknown vendor PTP opcodes on the Nikon D7500, **four are now
officially named** (from the official D7500 Command SDK) **and verified on the camera**.
The remaining **0x9520 / 0x9521** are only known from Z7 II research: 0x9520 matches
on-camera behavior (high confidence); 0x9521 could **not be reproduced** on the D7500
(every parameter shape returns `ParameterNotSupported`).

## Final results for the six opcodes

| opcode | Official name (Nikon D7500 Command SDK) | Parameters | Data direction | Status |
|---|---|---|---|---|
| **0x940D** | **GetPicCtrlDataEx** | P1 PicCtrlItem, P2 DefaultFlag (0=current/1=default), P3 ShootingMode (0=photo/1=movie) | camera→host PicCtrlData | ✅ verified (`[1,0,1]` → "STANDARD") |
| **0x940E** | **SetPicCtrlDataEx** | P1 PicCtrlItem, P2 ModifiedFlag, P3 FormatType, P4 ShootingMode | host→camera PicCtrlData | write — **not probed** |
| **0x940F** | **DeleteMovieCustomPicCtrl** | P1 CustomPicCtrlItem | none | delete — **not probed** |
| **0x9410** | **GetMoviePicCtrlCapability** | P1 PicCtrlItem | camera→host PictureControlCapabilityData | ✅ verified: 21 valid params, 39-byte answer |
| **0x9520** | not documented (only in OperationsSupported) | 1 param: **low byte 0x11 enable / 0x22 disable** a "service flag"; upper 8 bits ignored | — | ✅ verified (510 OK values) |
| **0x9521** | not documented (only in OperationsSupported) | P1 must be 0 (Z7 II research) | camera→host | ⚠️ PNS for every shape on D7500 |

- 0x940D answer: `01 00 00 53 54 41 4e 44 41 52 44 …` = "STANDARD" (32 bytes; `[2,0,1]`→NEUTRAL, `[8,0,1]`→AUTO).
- 0x9410 valid params: `1–8`, `0x65–0x68` (101–104), `0xC9–0xD1` (201–209); matches the official
  `MovieActivePicCtrlItem` enum (1 Standard / 2 Neutral / 3 Vivid / 4 Monochrome / 5 Portrait /
  6 Landscape / 7 Flat / 8 Auto; 201–209 custom picture control 1–9).
- 0x9520 scanned 0x101–0x10000: all 510 OK values are `(any upper 8 bits) | 0x11 or 0x22`,
  i.e. only the low byte matters (handler reads `*(char*)(param_2+0x14)` — consistent).
- 0x9521 shapes scanned: `[x]` 0–0x10000, `[x,0]` 0–0x100, `[0,x]` 0–0x10000,
  `[0,0,x]` 0–0x10000, `[0,x,0]`, `[0,0,0,x]`, `[0,x,0,0]`, 5-param combos, and the
  "upper byte = service ID" hypothesis (`0x9520 [(h<<8)|0x11]` → `0x9521 [h]`) —
  **all PNS / InvalidParameter, no OK**.

## Other established facts

### Firmware container (legacy Nikon format)

`D7500_0112.bin` (**26,055,123 bytes**, official C 1.12):

- 0x20-byte header + **32 spaces** (legacy label) at 0x20
- decryption: body XOR per 256-byte sector with `T1(256B) ^ (T2[i & 0xFF] ^ T3[(i>>8) & 0xFF])`
  (T1/T2/T3 from `key.json`, also works for D500; **that file is not in this repo**)
- decrypted body[0x20:]: `{u32 count, u32 dirsize}`, `dirsize = 48 + 32*count`
- directory entry **32 bytes**: `name[16] + BE32 offset + BE32 length`
- **3 modules** (D500 has 4):

| # | module | file offset | length |
|---|---|---|---|
| 1 | `a1450_011100.bin` | 0x90 | 1,048,578 (0x100002) |
| 2 | `_wma_ver01.11.00` | 0x100092 | 882,987 (0xD792B) |
| 3 | `b1450_112.bin` | 0x1D79BD | 24,123,366 (0x17017E6) |

- modules are contiguous, ending at a 16-byte trailer; **per-module CRC-16/XMODEM**
  (last 2 bytes of each module) + **package CRC-16/XMODEM** (trailer) — 3/3 + package OK
- header SHA-1 is keyed with K8 (`DC73A05066D1868C`): `SHA1(decrypted body[0x20:] || K8)`

### USB / PTP

- USB `04b0:0440`, interface class 6 / subclass 1 / protocol 1 (PTP),
  Bulk IN 0x81, Bulk OUT 0x02, Interrupt IN 0x83
- DeviceInfo: Model `D7500`, Serial `<redacted>`,
  DeviceVersion `V1.10`, VendorExtensionID **Microsoft** (`Microsoft.com/DeviceServices: 1.0`)
- **61 supported operations** (see [docs/04-device-and-probes.md](docs/04-device-and-probes.md))
- **22 properties** all read (BatteryLevel=100, ExposureTime=31, FNumber=500, …; vendor 0xD303/0xD406/0xD407)
- **GetVendorPropCodes (0x90CA)** → 436 bytes: `u32 count=216` + 216×u16 (0xD015…0xD314);
  vs libgphoto2 2.5.34: **57/216 have public names**
- **GetEventEx (0x941C)** → OK, `Data = 00 00 00 00` (4-byte event count 0)

### Reverse engineering: 28-byte dispatch records

- **Address mapping**: b1450 image base `0x10020000`, i.e. **file offset = VA − 0x10020000**
- record (28 bytes): `+0 u16 opcode | +4 attr | +8 ctx | +0xC pre | +0x10 prep | +0x14 exec | +0x18 traversal`
- **6 selector tables** (VA):

| table | VA | entries | covers |
|---|---|---|---|
| sel0 | 0x1155870C | 19 | 0x1000–0x1FFF |
| sel1 | 0x1155893C | 43 | includes 0x940D–0x9410, 0x941C, 0x941D, 0x9420 |
| sel2 | 0x11558E0C | 98 | 0xFC01… |
| sel3 | 0x115598E0 | 38 | 0x90E8… |
| sel4 | 0x11559D24 | 11 | 0x9509–0x950F + 0x9407–0x940A (= Z7 II table 4) |
| sel5 | 0x11559E74 | 3 | **0x9520, 0x9521, 0x9522** |

- dispatch: `FUN_00154ad0` (entry) → `FUN_00250c16` (select table) → `FUN_00250c48` (walk with
  28-byte stride, terminates on u16 @+0 == 0); table-pointer globals: `0x10250D98…0x10250DAC`;
  classifiers: `0x276AA6` etc.
- handler pointers (prep/exec/traversal):

| op | attr | prep | exec | traversal |
|---|---|---|---|---|
| 0x940D | 1 | 0x1034A273 | 0x1034A2BB | 0x10349EF1 |
| 0x940E | 0 | 0x10270CC1 (pre) | 0x1034A8C1/0x1034AE49 | — |
| 0x940F | — | 0x1034A39B | 0x1034A431 | — |
| 0x9410 | 1 | 0x1034A4A7 | 0x1034A4E1 | — |
| 0x9520 | 0 | 0x1030E387 | 0x1030E3B5 | 0x1030E385 |
| 0x9521 | 1 | 0x1030E387 | 0x1030E4DB | 0x1030E385 |

- `+4 attr` observed rule: **1 = data phase from camera (data in), 0 = no data / out**
- complete decompilation: `decompiled/` (Ghidra full C for the six handlers + helpers)
  + `disassembly/` (radare2 full `pdc` pseudo-C) — workflow in `docs/10` (zh/en)

### Shape of 0x9520 / 0x9521

- both handlers send cross-core messages to **0x10000000**
  (`FUN_102FEFCE` / `FUN_102FEE5A` / `FUN_102FEFFA`); the last goes to external ROM `0x400333xx`
- all globals involved are **RAM**: `DAT_1030E708=0x20000280`, `DAT_1030E70C=0x406B14DC`,
  `DAT_1030E710=0x1030E38B` (code)
- the **10-callback table** walked by `FUN_102FEE5A` is in RAM (`0x405C7EEC`) → no names statically
- prep of 0x9520/0x9521 = `return 1` (no validation); traversal is empty
- the official SDK gives no spec for these two (only OperationsSupported)
- no Microsoft DeviceServices (`0x9301–0x930A`) operations in D7500; the `0x9301..0x9304` byte hit
  is Thumb stack-store instructions, not an opcode table

## Repository layout

```
docs/01-firmware-container.md   firmware container / decryption / CRC / modules
docs/02-ptp-dispatch-tables.md  28-byte dispatch, 6 selector tables, handler addresses
docs/03-opcode-results.md       final results + evidence chain for the six opcodes
docs/04-device-and-probes.md    DeviceInfo / ops / props / 216 vendor codes
docs/05-safety-and-risk.md      safety gates, write-type opcode list, MTP restore
docs/06-methodology.md          toolchain, Ghidra, ptpy, blind scan & throughput
docs/07-open-questions.md       open questions (0x9521, "service")
docs/08-timeline.md             timeline
docs/09-official-sdk.md         official SDK acquisition & findings (no text copied)
docs/10-disassembly-process.zh.md / .en.md   full disassembly workflow (zh / en)
decompiled/                     Ghidra full decompilation C (+ README zh/en)
disassembly/                    radare2 full pdc outputs + pdc scripts + Ghidra logs
notes/                          original working notes (Chinese, most detailed)
data/                           vendor prop codes, handler data dumps, scan logs
tools/                          PTP probe scripts, blind scanner, Ghidra script
```

## Reproducing

1. **Driver**: Zadig 2.9 switches the camera from Windows MTP (WUDFWpdMtp) to **WinUSB**;
   then ptpy (libusb) talks directly. (Restore MTP: Device Manager → D7500 → Update driver →
   pick "MTP USB Device".)
2. **Python 3.11**: ptpy needs `collections.Sequence` shims (see headers of tools/*.py).
3. **Known opcodes must be passed as name strings** (otherwise `Dataphase operation code missmatch`).
4. **Static**: Ghidra 12.2 headless + JDK25, processor `ARM:LE:32:Cortex`,
   `-loader-baseAddr 0x10020000`, script `tools/ghidra/DecompileAt2.java`.
5. **Blind scan**: `tools/overnight_scan.py` (resumable, auto-reconnect, battery log) ≈ 1050/s.

## Safety & boundaries (important)

- **Gate 4: no firmware writing, no flashing.** Only read-only Get-type probes were used.
- **Never sent**: 0x940E (Set), 0x940F (Delete), and every libgphoto2 Write/action opcode
  (0x9402–0x9406, 0x940C, 0x941D, 0x9420, …).
- The driver was switched (WinUSB ↔ MTP) several times; always recoverable.
- This repo does **not** contain: Nikon firmware binaries, Nikon SDK originals/PDFs
  ("Confidential — Do Not Copy"), `key.json` (XOR tables), or any camera memory dump.

## Open questions / limitations

- **0x9521** never returned OK for any tested shape on D7500 (`PNS` / `InvalidParameter`).
- **What "service" means**: Z7 II docs use "service flag" in two contexts — the
  **firmware-update service** (F001/F002) and the **PTYP inner service table** — cannot tell
  which 0x9520/0x9521 refers to.
- The official D7500 SDK (Command 410 pp + MAID3/Type0021) can talk to the camera
  (`Type0021Ctrl.exe` verified) but has **no "service" concept**; D7500 also has no
  Microsoft DeviceServices 0x93xx operations.
- Further progress needs runtime RAM (UART0 T-Monitor), internal Nikon material, or an
  environment where the "service" actually gets registered / populated.

## References & credits

**Full credit list: [CREDITS.md](CREDITS.md)** (JKWTCN, noahengelking, iampaulc, plus earlier
firmware-tooling authors LuoStickmin, WonderLantern, new-Beginner, …). Highlights:

- [JKWTCN/z72-qemu](https://github.com/JKWTCN/z72-qemu) — Z7 II PTP research (0x9520/0x9521 semantics)
- [noahengelking/nikon-d7500-firmware-notes](https://github.com/noahengelking/nikon-d7500-firmware-notes) — independent D7500 container/CRC verification
- [iampaulc/nikon-d7500-firmware-tools](https://github.com/iampaulc/nikon-d7500-firmware-tools) — D7500 b1450 Ghidra decompilation
- libgphoto2 2.5.34 (`ptp.h`) — public names for 10 of the 15 vendor opcodes
- Nikon D7500 Command SDK / MAID3 Type0021 docs (downloaded via official application; conclusions only)
- Nikon official firmware 1.12 (hash matches the official download)

## Disclaimer

Interoperability research / study only; not affiliated with Nikon. All trademarks belong to
their owners. Do not use this repository in ways that violate copyright or license law.
