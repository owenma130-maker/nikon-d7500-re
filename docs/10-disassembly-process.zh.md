# 10 · 完整反汇编过程

> 本页是**完整流程**：从固件容器 → 切片 → radare2 全量 pdc（伪 C）→ Ghidra 重点函数反编译。
> English: [10-disassembly-process.en.md](10-disassembly-process.en.md)

## 0. 目标与产物

- 输入：`D7500_0112.bin`（官方 C 1.12）
- 主目标：`b1450_112.bin`（模块 3，24,123,366 B）
- 两条工具链：
  1. **radare2 + pdc**：对全部 r2 发现函数批量做伪 C 反编译 → 全量清单（`disassembly/pdc_*.txt`）
  2. **Ghidra 12.2**：对 6 个 opcode 的 handler/子函数做**完整 C 反编译**（`decompiled/v6_*.c`）

## 1. 固件解密与切片

1. `tools/inspect_fw.py` 的 `load_key("key.json")` + `decrypt()` 解出明文 body（见 docs/01）
2. 按目录项取出模块 3：`b1450_112.bin`（off 0x1D79BD, len 0x17017E6）→
   `mods/b1450_112_bin.bin`（24,123,366 B）
3. 分块（`slice_b1450.py` 把 16-bit 代码段和 32-bit/ARM 段分开）：
   - 16-bit 代码按 0x40000 切片为 `c_00.bin … c_12.bin`
   - ARM 段为 `a_00.bin`（32-bit）
   - 切片脚本：`disassembly/pdc_all.py` 里能看到 chunk → 文件映射

## 2. radare2 全量 pdc

脚本：`disassembly/pdc_all.py`（主力，第一遍）、`pdc_resume.py`（补跑）、
`pdc_tail.py`（0x10240000–0x10340000 + ARM 段）、`pdc_batch2.py`（top-300）。

### 2.1 第一遍 `pdc_all.py`

```python
R2 = r"...\radare2-6.2.6-w64\bin\radare2.exe"
FUNCS = r"...\r2_funcs.json"
OUT = r"...\pdc_all.txt"
PER_SESSION = 50
MAX_SIZE = 4096
```

- 读 `r2_funcs.json`（r2 分析出的函数表），过滤 `0 < size <= 4096`
- 按 chunk 分组；每个 chunk 的 radare2 命令：

```bash
radare2 -q -2 -e scr.color=0 -a arm -b <16|32> -m <chunk> \
  -c "aaa; s 0x<addr>; pdc; s 0x<addr2>; pdc; ..." <chunk.bin>
```

- 每批 50 个函数；`-b 16`（Thumb）除 ARM 段（`-b 32`）
- 输出累积写入 `pdc_all.txt`

**注意基准**：r2 的 chunk 映射起点在 0x10000000（脚本 `-m <chunk>`）；Ghidra 反编译用的是
**0x10020000** 基址（已修正的正解）。两者显示的地址可能相差 **0x20000**，对照时需换算。

### 2.2 补跑与 tail

- `pdc_resume.py`：只为 `pdc_all.txt` 里还不存在的函数补 pdc，带进度日志
- `pdc_tail.py`：补跑 **0x10240000–0x10340000** 与 ARM 段，写 `pdc_tail.txt`
- `pdc_batch2.py`：按入度（被引次数）取 top-300 函数 → `pdc_top300.txt`
- 合并统计：**14,831 个函数**（r2 总量 15,963，覆盖率 ~93%）

### 2.3 产物

| 文件 | 大小 | 内容 |
|---|---|---|
| `disassembly/pdc_all.txt` | 25.4 MB | 全量 pdc（10,109 个 `void fcn.xxx` 函数块） |
| `disassembly/pdc_tail.txt` | 6.4 MB | tail 区 + ARM 段的 pdc |
| `disassembly/pdc_top300.txt` | 0.56 MB | 入度 top-300 的 pdc |

### 2.4 后处理脚本（同目录）

- `classify_all.py`：全量分类（涉及 MMIO 窗口、子模式等）
- `pattern_class.py`：基于模式的语义分类
- 更多分析脚本在原始工作区，未全部收录（可参考 notes/RE_MASTER_INDEX.md）

### 2.5 局限

- `pdc` 是 r2 的**伪反编译器**，不是 IDA/Ghidra 级别；寄存器、调用约定会丢失一些信息
- `svc` 在 pdc 输出里呈现方式特殊（统计会低估）
- pdc 没有类型信息；结构体/枚举要靠 Ghidra/C 源码与实测结合

## 3. Ghidra 完整反编译（6 个 handler）

### 3.1 环境

- Ghidra **12.2**，需要 JDK 25；`analyzeHeadless`（batch）
- 处理器语言：**`ARM:LE:32:Cortex`**（Thumb 代码必须用 Cortex；用 ARM 语言会 "bad instruction data"）
- 装载基址：**`-loader-baseAddr 0x10020000`**
- 导入文件：`mods/b1450_112_bin.bin`（24,123,366 B）
- 脚本：`tools/ghidra/DecompileAt2.java`

### 3.2 命令（PowerShell 示例）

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

`DecompileAt2.java` 行为：

1. 读脚本参数：`outFile` + 一串地址
2. 对每个地址：若 Ghidra 没识别为函数 → `DisassembleCommand` 反汇编 + `CreateFunctionCmd`
3. `DecompInterface.decompileFunction(f, 90, monitor)` → 输出完整 C 代码到 outFile

### 3.3 本次跑过的 5 组（对应 `decompiled/`）

| 输出 | 地址列表 | 内容 |
|---|---|---|
| `v6_handlers_t.c` | `0x1034A2BA 0x1034AE48 0x1034A430 0x1034A4E0 0x1030E3B4 0x1030E4DA` | 6 个 opcode 的 handler（exec） |
| `v6_subs.c` | `0x1034AE8E … 0x1034AE9A` 等 17 个 | handler 的子函数 |
| `v6_an.c` | `0x1034A6A0 0x1034A6AE` | 值映射器 |
| `v6_svc.c` | `0x102FEFCE 0x102FEE5A 0x102FEFFA` | 跨核消息函数 |
| `v6_prep.c` | `0x1030E386 0x1030E384` | 0x9520/0x9521 的 prep/traversal |

Ghidra 运行日志（已清洗本地路径）：`disassembly/ghidra_logs/ghidra_v6*.log`。

### 3.4 反编译结论摘要

- `v6_handlers_t.c`：6 个 exec handler；0x9410 组 39 字节块；0x940D 遍历 21 项表 0x115936F0；
  0x940E 选值映射器并调子函数；0x940F 调 `FUN_102A3CB0`；0x9520/0x9521 往 0x10000000 发消息
- `v6_subs.c`：`FUN_1034AE8E`（读 2 short）、`FUN_1034ACBE`/`FUN_1034ABDE`、
  `FUN_102A3CB0`、`FUN_1021C974`（返回 39 字节块）等
- `v6_an.c`：`v==0x80 → 0`，否则 `(v+0x80)&0xFF` / `(v*4+0x80)&0xFF`
- `v6_svc.c`：`FUN_102FEFCE` → 间接调 `piVar1[2]`；`FUN_102FEE5A` → 遍历 10 个回调；
  `FUN_102FEFFA` → `thunk_EXT_FUN_40033390(..., 0x10000000, ..., 5000)`（外部 ROM）
- `v6_prep.c`：`prep = return 1`，`traversal` 空函数

## 4. 复现步骤（汇总）

1. 解固件 → 取 b1450 → 切片（`slice_b1450.py` / `pdc_all.py` 的映射）
2. (可选) r2：`aaa` + 每函数 `pdc`，`pdc_all.py` 批量跑 → `pdc_all.txt`
3. Ghidra：导入、`ARM:LE:32:Cortex`、base 0x10020000，`DecompileAt2.java` 输出
4. 结合实测 PTP 数据（`data/`）与官方 SDK 文档，交叉验证

## 5. 相关文件

- `disassembly/pdc_*.txt`、`disassembly/pdc_*.py`
- `disassembly/ghidra_logs/`
- `decompiled/README.zh.md`
- `tools/ghidra/DecompileAt2.java`
- `notes/PTP_VENDOR_SAFETY.md`（§二十–§二十六 为反汇编部分）
