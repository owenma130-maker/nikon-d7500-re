# 10 · Full Disassembly Process

> This page describes the **complete workflow**: firmware container → slicing →
> radare2 full `pdc` (pseudo-C) → Ghidra decompilation of the key handlers.
> 中文版: [10-disassembly-process.zh.md](10-disassembly-process.zh.md)

## 0. Goal & Deliverables

- Input: `D7500_0112.bin` (official C 1.12)
- Main target: `b1450_112.bin` (module 3, 24,123,366 B)
- Two toolchains:
  1. **radare2 + pdc** — batch pseudo-decompile of every function radare2 finds
     → full listing (`disassembly/pdc_*.txt`)
  2. **Ghidra 12.2** — full C decompilation of the six-opcode handlers and helpers
     (`decompiled/v6_*.c`)

## 1. Firmware Decrypt & Slicing

1. `tools/inspect_fw.py`: `load_key("key.json")` + `decrypt()` (see docs/01)
2. Extract module 3 `b1450_112.bin` (off 0x1D79BD, len 0x17017E6) →
   `mods/b1450_112_bin.bin` (24,123,366 B)
3. Split (`slice_b1450.py` separates the 16-bit code and the 32-bit/ARM part):
   - 16-bit code in 0x40000 slices: `c_00.bin … c_12.bin`
   - ARM part: `a_00.bin` (32-bit)

## 2. radare2 full pdc

Scripts: `disassembly/pdc_all.py` (main, first pass), `pdc_resume.py` (fill gaps),
`pdc_tail.py` (0x10240000–0x10340000 + ARM), `pdc_batch2.py` (top-300).

### 2.1 First pass `pdc_all.py`

```python
R2 = r"...\radare2-6.2.6-w64\bin\radare2.exe"
FUNCS = r"...\r2_funcs.json"
OUT = r"...\pdc_all.txt"
PER_SESSION = 50
MAX_SIZE = 4096
```

- Reads `r2_funcs.json`, keeps `0 < size <= 4096`
- Groups by chunk; per chunk runs:

```bash
radare2 -q -2 -e scr.color=0 -a arm -b <16|32> -m <chunk> \
  -c "aaa; s 0x<addr>; pdc; s 0x<addr2>; pdc; ..." <chunk.bin>
```

- 50 functions per session; `-b 16` (Thumb), `-b 32` for the ARM part
- Appends to `pdc_all.txt`

**Base note**: r2 chunk mapping starts at 0x10000000 (the `-m <chunk>` argument);
Ghidra used the corrected base **0x10020000**. Addresses in the two outputs may differ
by **0x20000** — convert when cross-referencing.

### 2.2 Resume / tail

- `pdc_resume.py`: re-run pdc only for functions missing from `pdc_all.txt`, with a log
- `pdc_tail.py`: 0x10240000–0x10340000 + ARM part → `pdc_tail.txt`
- `pdc_batch2.py`: top-300 by in-degree → `pdc_top300.txt`
- Combined: **14,831 functions** (r2 found 15,963 → ~93 % coverage)

### 2.3 Outputs

| File | Size | Content |
|---|---|---|
| `disassembly/pdc_all.txt` | 25.4 MB | full pdc (10,109 `void fcn.xxx` blocks) |
| `disassembly/pdc_tail.txt` | 6.4 MB | tail region + ARM pdc |
| `disassembly/pdc_top300.txt` | 0.56 MB | top-300 by in-degree |

### 2.4 Post-processing (same folder)

- `classify_all.py` — classification (MMIO windows, sub-patterns, …)
- `pattern_class.py` — pattern-based semantic classification
- More analysis scripts exist in the original workspace (see `notes/RE_MASTER_INDEX.md`)

### 2.5 Limitations

- `pdc` is radare2's **pseudo-decompiler**, not IDA/Ghidra quality — registers and
  calling conventions are partly lost
- `svc` is rendered in an unusual way (counts are underestimated)
- no type info; structs/enums must be reconstructed from Ghidra output + runtime data

## 3. Ghidra full decompilation (the 6 handlers)

### 3.1 Environment

- Ghidra **12.2**, JDK 25; `analyzeHeadless` (batch)
- Processor: **`ARM:LE:32:Cortex`** — Thumb code must use the Cortex language
  (plain ARM yields "bad instruction data")
- Load base: **`-loader-baseAddr 0x10020000`**
- Imported file: `mods/b1450_112_bin.bin` (24,123,366 B)
- Script: `tools/ghidra/DecompileAt2.java`

### 3.2 Command (PowerShell example)

```powershell
$gh  = '...\ghidra_12.2_PUBLIC\support\analyzeHeadless.bat'
$proj = '...\ghidra_proj'
& $gh $proj V6T -import '...\b1450_112_bin.bin' `
  -processor 'ARM:LE:32:Cortex' -loader-baseAddr 0x10020000 `
  -analysisTimeoutPerFile 2400 `
  -scriptPath '...\ghidra_scripts' `
  -postScript DecompileAt2.java out.c 0x1034A2BA 0x1034AE48 0x1034A430 0x1034A4E0 0x1030E3B4 0x1030E4DA `
  -deleteProject
```

`DecompileAt2.java` behaviour:

1. arguments: `outFile` + addresses
2. for each address: if Ghidra has no function → `DisassembleCommand` + `CreateFunctionCmd`
3. `DecompInterface.decompileFunction(f, 90, monitor)` → writes full C to `outFile`

### 3.3 Runs producing `decompiled/`

| Output | Addresses | Content |
|---|---|---|
| `v6_handlers_t.c` | `0x1034A2BA 0x1034AE48 0x1034A430 0x1034A4E0 0x1030E3B4 0x1030E4DA` | exec handlers of the six opcodes |
| `v6_subs.c` | `0x1034AE8E … 0x1034AE9A` (17 addresses) | handler sub-functions |
| `v6_an.c` | `0x1034A6A0 0x1034A6AE` | value mappers |
| `v6_svc.c` | `0x102FEFCE 0x102FEE5A 0x102FEFFA` | cross-core message functions |
| `v6_prep.c` | `0x1030E386 0x1030E384` | prep/traversal of 0x9520/0x9521 |

Ghidra run logs (local paths scrubbed): `disassembly/ghidra_logs/ghidra_v6*.log`.

### 3.4 Decompilation summary

- `v6_handlers_t.c`: six exec handlers; 0x9410 assembles a 39-byte block; 0x940D walks
  the 21-entry table at 0x115936F0; 0x940E picks a value mapper; 0x940F calls
  `FUN_102A3CB0`; 0x9520/0x9521 send cross-core messages to 0x10000000
- `v6_subs.c`: `FUN_1034AE8E` (reads 2 shorts), `FUN_1034ACBE`/`FUN_1034ABDE`,
  `FUN_102A3CB0`, `FUN_1021C974` (returns the 39-byte block), …
- `v6_an.c`: `v==0x80 → 0`, else `(v+0x80)&0xFF` / `(v*4+0x80)&0xFF`
- `v6_svc.c`: `FUN_102FEFCE` → indirect `piVar1[2]`; `FUN_102FEE5A` → loops over 10
  callbacks; `FUN_102FEFFA` → `thunk_EXT_FUN_40033390(..., 0x10000000, ..., 5000)` (external ROM)
- `v6_prep.c`: `prep = return 1`, `traversal` empty

## 4. Reproduce (summary)

1. Decrypt firmware → extract b1450 → slice (`slice_b1450.py` / mapping in `pdc_all.py`)
2. (optional) r2: `aaa` + `pdc` per function, batch via `pdc_all.py` → `pdc_all.txt`
3. Ghidra: import, `ARM:LE:32:Cortex`, base 0x10020000, `DecompileAt2.java`
4. Cross-check against runtime PTP data (`data/`) and official SDK docs

## 5. Related files

- `disassembly/pdc_*.txt`, `disassembly/pdc_*.py`
- `disassembly/ghidra_logs/`
- `decompiled/README.en.md`
- `tools/ghidra/DecompileAt2.java`
- `notes/PTP_VENDOR_SAFETY.md` (§20–§26 cover the disassembly part)
