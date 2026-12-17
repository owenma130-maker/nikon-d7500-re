# disassembly · radare2 full pdc pseudo-decompilation + Ghidra logs

> Workflow: [docs/10-disassembly-process.en.md](../docs/10-disassembly-process.en.md)
> 中文: [README.zh.md](README.zh.md)

## Contents

| File | Size | Description |
|---|---|---|
| `pdc_all.txt` | 25.4 MB | full r2 pdc output (`void fcn.xxxx` blocks, 10,109 functions) |
| `pdc_tail.txt` | 6.4 MB | extra pass: 0x10240000–0x10340000 + ARM |
| `pdc_top300.txt` | 0.56 MB | pdc of top-300 by in-degree |
| `pdc_all.py` | — | first pass batch pdc (chunk mapping, 50 funcs/session) |
| `pdc_resume.py` | — | only functions missing from pdc_all.txt |
| `pdc_tail.py` | — | tail region + ARM |
| `pdc_batch.py` / `pdc_batch2.py` | — | in-degree ranking / top-300 |
| `classify_all.py` | — | classification (MMIO windows, sub-patterns, …) |
| `pattern_class.py` | — | pattern-based semantic classification |
| `ghidra_logs/ghidra_v6*.log` | 6 × ~50 KB | Ghidra batch logs (local paths scrubbed) |

## Workflow (summary)

1. `mods/b1450_112_bin.bin` (decrypted module 3) is sliced into `c_00..c_12.bin`
   (0x40000 each, 16-bit) and `a_00.bin` (ARM, 32-bit); mapping starts at `0x10000000`
2. `pdc_all.py` reads `r2_funcs.json`, keeps functions with `0 < size <= 4096`, and runs
   `radare2 -q -2 -e scr.color=0 -a arm -b 16 -m <chunk> -c "aaa; s 0x..; pdc; ..." <chunk.bin>`
3. Outputs accumulate into `pdc_all.txt`; `pdc_tail.py` adds the tail; `pdc_batch2.py` top-300
4. Total **14,831 functions** vs 15,963 found by r2 (~93 %)

## Notes

- **Address base**: r2 chunks start at 0x10000000; Ghidra used the corrected 0x10020000
  base — a 0x20000 offset may appear when comparing
- `pdc` is a pseudo-decompiler, not Ghidra-level; `svc` rendering causes undercounts
- The `R2` / `FUNCS` / `OUT` paths in the scripts are the original author's workspace
  paths and must be changed
- These scripts need radare2 6.2.6 (`radare2.exe`) and `r2_funcs.json` (r2 `aflj` output)
