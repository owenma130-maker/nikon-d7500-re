# decompiled · Ghidra 完整反编译输出（C）

> 生成方式见 [docs/10-disassembly-process.zh.md](../docs/10-disassembly-process.zh.md)
> English: [README.en.md](README.en.md)

Ghidra 12.2，语言 `ARM:LE:32:Cortex`（Thumb），基址 `0x10020000`，
脚本 `tools/ghidra/DecompileAt2.java`。函数地址 = 文件偏移 + 0x10020000。

| 文件 | 含函数（`// ---- requested` 地址） | 内容 |
|---|---|---|
| `v6_handlers_t.c` | 0x1034A2BA, 0x1034AE48, 0x1034A430, 0x1034A4E0, 0x1030E3B4, 0x1030E4DA | 6 个 opcode 的 exec handler |
| `v6_subs.c` | 0x1034AE8E, 0x1034AE76, 0x1034AF14, 0x1034ACBE, 0x1034ABDE, 0x102A3CB0, 0x102A0592, 0x102A0884, 0x1021C974, 0x1021C8DE, 0x1021C7C0, 0x1029F87C, 0x10381F50, 0x1023686C, 0x102368D4, 0x1034A01A, 0x1034AE9A | handler 的子函数（17 个） |
| `v6_an.c` | 0x1034A6A0, 0x1034A6AE | 两个值映射器（0x940E 用） |
| `v6_svc.c` | 0x102FEFCE, 0x102FEE5A, 0x102FEFFA | 0x9520/0x9521 的跨核消息函数 |
| `v6_prep.c` | 0x1030E386, 0x1030E384 | 0x9520/0x9521 的 prep / traversal |

## 逐文件要点

### v6_handlers_t.c
- 0x940D (thunk_FUN_1034a0fc)：遍历 21 项表 0x115936F0（= 0x9410 接受的 21 个 ID）
- 0x940E：读 char@+0x14 与 int@+0x10，把值映射函数指针写入 `_DAT_1034AF00`
  （0x1034A6A1 / 0x1034A6AF），再调 FUN_1034ACBE 或 FUN_1034ABDE
- 0x940F：调 FUN_1034AE8E（读 2 short）→ FUN_102A3CB0
- 0x9410：构造 0x27 = 39 字节块，经 FUN_1021C974 返回
- 0x9520 / 0x9521：往 0x10000000 发跨核消息（FUN_102FEFCE / FUN_102FEE5A / FUN_102FEFFA）

### v6_subs.c
17 个子函数（见上表）。

### v6_an.c
- 0x1034A6A0: `v==0x80 → 0`，否则 `(v+0x80)&0xFF`
- 0x1034A6AE: `v==0x80 → 0`，否则 `(v*4+0x80)&0xFF`

### v6_svc.c
- 0x102FEFCE：间接调 `piVar1[2]`
- 0x102FEE5A：遍历 10 个回调（表在 RAM 0x405C7EEC）
- 0x102FEFFA：`thunk_EXT_FUN_40033390(..., 0x10000000, ..., 5000)`（外部 ROM 0x400333xx）

### v6_prep.c
- prep 0x1030E386：`return 1`（无校验）；traversal 0x1030E384：空

## 注意事项

- 反编译为 Ghidra 自动产物，变量名/类型是 Ghidra 推断，可能不精确
- 更高层的语义解读见 `notes/PTP_VENDOR_SAFETY.md` §二十–§二十六
