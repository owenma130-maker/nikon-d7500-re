# 02 · PTP 厂商分派表（b1450, C1.12）

> 地址约定：b1450 镜像加载基址 **0x10020000**，`file offset = VA − 0x10020000`。
> 反编译：Ghidra，`ARM:LE:32:Cortex`（Thumb），`-loader-baseAddr 0x10020000`。

## 1. 分派链

```
FUN_00154ad0  入口（dispatcher）
   └─ FUN_00250c16  选表（按 opcode 跑分类器，选 6 张表之一）
        └─ FUN_00250c48  线性查表（28 字节 stride；+0 u16 opcode，0 终止）
             └─ 记录: prep / exec / traversal 回调
```

- 表指针 globals：`0x10250D98 … 0x10250DAC`
- 分类器函数（file offsets）：`0x276AA6`(0x1000–0x1FFF)、`0x276AB6`(0x92E0–0x92FF)、
  `0x276AC8`(0xFxxx/0x9C00–0x9E00)、`0x276AE8`(0x91xx)、`0x276AF8`(0x9520–0x9529)、
  `0x276B0A`(0x9407–0x940A / 0x9509–0x950F)、`0x276B24`(0x90E8–0x90FE / 0x9350– / 0x9411)、
  `0x276B42`(其余 0x9xxx)
- 早期误判：曾把 12 字节 `{u32 op, u32 p1, u32 p2}` 形状当作主表（0x10869104 / 0x1128B0C4），
  后来证实真正被 dispatcher 使用的是 **28 字节记录**；12 字节表另有用途/疑似旧路径
  （**相关 0x940D–0x9410 的 12 字节表关系未证实**，已在主索引中撤回该推断）。

## 2. 记录布局（28 字节）

| 偏移 | 字段 |
|---|---|
| +0x00 | u16 opcode（0 终止） |
| +0x04 | attr（可观察：1 = data-in / 0 = 无数据或 out） |
| +0x08 | ctx |
| +0x0C | pre（可选前置） |
| +0x10 | prep（参数准备） |
| +0x14 | exec（执行） |
| +0x18 | traversal（数据阶段遍历） |

## 3. 6 张选择器表

| 表 | VA | 项数 | 覆盖 |
|---|---|---|---|
| sel0 | 0x1155870C | 19 | 0x1000–0x1FFF |
| sel1 | 0x1155893C | 43 | 含 0x940D–0x9410、0x941C、0x941D、0x9420 |
| sel2 | 0x11558E0C | 98 | 0xFC01… |
| sel3 | 0x115598E0 | 38 | 0x90E8… |
| sel4 | 0x11559D24 | 11 | 0x9509–0x950F + 0x9407–0x940A（= Z7 II 表 4） |
| sel5 | 0x11559E74 | 3 | **0x9520, 0x9521, 0x9522** |

## 4. 6 个 op 的 handler 指针

| op | attr | pre | prep | exec | traversal |
|---|---|---|---|---|---|
| 0x940D | 1 | — | 0x1034A273 | 0x1034A2BB | 0x10349EF1 |
| 0x940E | 0 | 0x10270CC1 | 0x1034A8C1 | 0x1034AE49 | — |
| 0x940F | — | — | 0x1034A39B | 0x1034A431 | — |
| 0x9410 | 1 | — | 0x1034A4A7 | 0x1034A4E1 | — |
| 0x9520 | 0 | — | 0x1030E387 | 0x1030E3B5 | 0x1030E385 |
| 0x9521 | 1 | — | 0x1030E387 | 0x1030E4DB | 0x1030E385 |

（未列出的 pre 表示该 op 记录里没有/未取到；原始记录以 `notes/PTP_VENDOR_SAFETY.md` §二十一、§二十二为准。）

## 5. handler 反编译要点

输出文件在 `tools/ghidra/`：`v6_handlers_t.c`、`v6_subs.c`、`v6_an.c`、`v6_svc.c`、`v6_prep.c`。

### 0x940D（thunk_FUN_1034a0fc）
循环 0x15 = **21 项**，遍历表 `0x115936F0`——正是 0x9410 接受的 21 个 ID
（1–8、0x65–0x68、0xC9–0xD1）；表后有一张 category 字节表（+0x40，值 0/1/2/3）。

### 0x940E（FUN_1034a48）
读 `char` @ param+0x14、`int` @ param+0x10，把值映射函数指针存进 `_DAT_1034AF00`
（`0x1034A6A1` / `0x1034A6AF`），然后调 `FUN_1034ACBE` 或 `FUN_1034ABDE(cVar1)`。
值映射器：
- `0x1034A6A0`: `v == 0x80 ? 0 : (v + 0x80) & 0xFF`
- `0x1034A6AE`: `v == 0x80 ? 0 : (v*4 + 0x80) & 0xFF`

（值域里的 0x80=“自动/默认”哨兵，与官方 DefaultFlag/枚举语义相符）

### 0x940F（FUN_1034a430）
用 `FUN_1034AE8E`（读 2 个 short）并调 `FUN_102A3CB0`。

### 0x9410（FUN_1034a4e0）
构造 0x27 = **39 字节** 的块，经 `FUN_1021c974` 返回（= 实测 39 字节 PictureControlCapabilityData）。

### 0x9520 / 0x9521
两个 handler 都往 **0x10000000** 发跨核消息：
- `FUN_102FEFCE(0x10000000)`：间接调 `piVar1[2]`
- `FUN_102FEE5A(DAT_1030e708(, +2), puVar6)`：遍历 10 回调（表指针 RAM `0x405C7EEC`）
- `FUN_102FEFFA(0x10000000, &buf, 5000)`：`thunk_EXT_FUN_40033390(...)`（外部 ROM 0x400333xx）

handler 用到的全局：
| 全局 | 值 | 性质 |
|---|---|---|
| DAT_1030E708 | 0x20000280 | RAM |
| DAT_1030E70C | 0x406B14DC | RAM |
| DAT_1030E710 | 0x1030E38B | 代码（Thumb） |

- 0x9520 handler 只读参数的低字节：`*(char*)(param_2 + 0x14)` →
  与实测“只看低字节（0x11 启用 / 0x22 关闭）”一致
- prep 回调 `0x1030E387` = `return 1`；traversal `0x1030E385` 为空
- 参数校验不在 prep —— 在更外层的分派/包检查

## 6. 与 Z7 II 的对照

- Z7 II 也是 28 字节记录、同样布局
- sel4（0x9509–0x950F + 0x9407–0x940A）与 Z7 II 的“表 4”完全一致
- 0x9520/0x9521 的语义取自 Z7 II 研究（JKWTCN/z72-qemu）

## 7. 另一组相关表

- `OperationsSupported`（固件内，按模式多份）：
  - `0x16FE9C0` 起 60 项：`0x1003…0x9520,0x9521,0x9522`（0 终止）
  - `0x16FEA40` 起：另一份（含 0x9801..0x9805）
  - `0x16FEAC0` 起：`0x4001…0xC101…0x5003…`（另一模式）
- `0x16FE9C0` 之前/之后还有事件、属性数组（见 `notes/PTP_RUNTIME.md` §5）
