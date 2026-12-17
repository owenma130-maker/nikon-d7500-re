# disassembly · radare2 全量 pdc 伪反编译 + Ghidra 日志

> 流程说明见 [docs/10-disassembly-process.zh.md](../docs/10-disassembly-process.zh.md)
> English: [README.en.md](README.en.md)

## 内容

| 文件 | 大小 | 说明 |
|---|---|---|
| `pdc_all.txt` | 25.4 MB | r2 全量 pdc 输出（`void fcn.xxxx` 函数块，10,109 个） |
| `pdc_tail.txt` | 6.4 MB | 补跑 0x10240000–0x10340000 与 ARM 段 |
| `pdc_top300.txt` | 0.56 MB | 入度 top-300 函数的 pdc |
| `pdc_all.py` | — | 第一遍批量 pdc（chunk 映射 + 每批 50 函数） |
| `pdc_resume.py` | — | 只补 pdc_all.txt 里还没有的函数 |
| `pdc_tail.py` | — | tail 段 + ARM |
| `pdc_batch.py` / `pdc_batch2.py` | — | 入度排序 / top-300 |
| `classify_all.py` | — | 全量分类（MMIO 窗口、子模式…） |
| `pattern_class.py` | — | 模式语义分类 |
| `ghidra_logs/ghidra_v6*.log` | 6 × ~50 KB | Ghidra batch 运行日志（已清洗本地路径） |

## 流程（摘要）

1. `mods/b1450_112_bin.bin`（解出的模块 3）被切成 `c_00..c_12.bin`（0x40000/片，16-bit）
   与 `a_00.bin`（ARM，32-bit）；映射起点 `0x10000000`
2. `pdc_all.py` 读 `r2_funcs.json`，对 `0 < size <= 4096` 的函数分批跑：
   `radare2 -q -2 -e scr.color=0 -a arm -b 16 -m <chunk> -c "aaa; s 0x..; pdc; ..." <chunk.bin>`
3. 输出合并进 `pdc_all.txt`；`pdc_tail.py` 补 tail；`pdc_batch2.py` 取 top-300
4. 合计 **14,831 个函数** / r2 发现 15,963（约 93%）

## 注意

- **地址基准**：r2 chunk 从 0x10000000 起；Ghidra 用修正后的 0x10020000 基址，
  两者显示可能相差 0x20000
- `pdc` 是伪 C 反编译器，不是 Ghidra 级别；`svc` 的呈现方式会导致统计偏低
- 脚本里的 `R2`/`FUNCS`/`OUT` 路径是原作者工作区路径，需要改成自己的
- 这些 `pdc_*.py` 依赖 radare2 6.2.6（`radare2.exe`）与 `r2_funcs.json`（r2 `aflj` 输出）
