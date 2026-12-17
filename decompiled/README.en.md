# decompiled · Ghidra full decompilation output (C)

> How it was produced: [docs/10-disassembly-process.en.md](../docs/10-disassembly-process.en.md)
> 中文: [README.zh.md](README.zh.md)

Ghidra 12.2, language `ARM:LE:32:Cortex` (Thumb), base `0x10020000`,
script `tools/ghidra/DecompileAt2.java`. Function address = file offset + 0x10020000.

| File | Functions (`// ---- requested` addresses) | Content |
|---|---|---|
| `v6_handlers_t.c` | 0x1034A2BA, 0x1034AE48, 0x1034A430, 0x1034A4E0, 0x1030E3B4, 0x1030E4DA | exec handlers of the six opcodes |
| `v6_subs.c` | 0x1034AE8E, 0x1034AE76, 0x1034AF14, 0x1034ACBE, 0x1034ABDE, 0x102A3CB0, 0x102A0592, 0x102A0884, 0x1021C974, 0x1021C8DE, 0x1021C7C0, 0x1029F87C, 0x10381F50, 0x1023686C, 0x102368D4, 0x1034A01A, 0x1034AE9A | handler helpers (17) |
| `v6_an.c` | 0x1034A6A0, 0x1034A6AE | two value mappers (used by 0x940E) |
| `v6_svc.c` | 0x102FEFCE, 0x102FEE5A, 0x102FEFFA | cross-core message functions (0x9520/0x9521) |
| `v6_prep.c` | 0x1030E386, 0x1030E384 | prep / traversal of 0x9520/0x9521 |

## Per-file notes

### v6_handlers_t.c
- 0x940D (thunk_FUN_1034a0fc): walks the 21-entry table at 0x115936F0 (= the 21 IDs accepted by 0x9410)
- 0x940E: reads char@+0x14 and int@+0x10, stores a value-mapper pointer in `_DAT_1034AF00`
  (0x1034A6A1 / 0x1034A6AF), then calls FUN_1034ACBE or FUN_1034ABDE
- 0x940F: FUN_1034AE8E (reads 2 shorts) → FUN_102A3CB0
- 0x9410: builds a 0x27 = 39-byte block, returned via FUN_1021C974
- 0x9520 / 0x9521: send cross-core messages to 0x10000000
  (FUN_102FEFCE / FUN_102FEE5A / FUN_102FEFFA)

### v6_subs.c
17 helper functions (see table above).

### v6_an.c
- 0x1034A6A0: `v==0x80 → 0`, else `(v+0x80)&0xFF`
- 0x1034A6AE: `v==0x80 → 0`, else `(v*4+0x80)&0xFF`

### v6_svc.c
- 0x102FEFCE: indirect call `piVar1[2]`
- 0x102FEE5A: loops over 10 callbacks (table in RAM 0x405C7EEC)
- 0x102FEFFA: `thunk_EXT_FUN_40033390(..., 0x10000000, ..., 5000)` (external ROM 0x400333xx)

### v6_prep.c
- prep 0x1030E386: `return 1` (no validation); traversal 0x1030E384: empty

## Caveats

- Auto-generated Ghidra output: variable names/types are inferred and may be imprecise
- Higher-level interpretation: `notes/PTP_VENDOR_SAFETY.md` §20–§26
