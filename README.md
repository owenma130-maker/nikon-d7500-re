# Nikon D7500 (EXPEED 5) — 固件静态分析 + USB/PTP 厂商操作码研究

**中文** | [English](README.en.md)

> 2026-12-17 · 真机只读探测 + Ghidra 静态反编译 · **不写固件、不刷机、不写相机**
> 全程所有信息来自：官方固件镜像、官方 SDK 文档、公开上游资料、以及只读 PTP 探测。
>
> **语言 / Languages**：英文版 **[README.en.md](README.en.md)**；完整反汇编过程另有英文版
> [`docs/10-disassembly-process.en.md`](docs/10-disassembly-process.en.md)，
> 目录说明中/英：[`decompiled/README.en.md`](decompiled/README.en.md)、
> [`disassembly/README.en.md`](disassembly/README.en.md)。

## 一句话结果

Nikon D7500 的 6 个"未知"厂商 PTP 操作码，在拿到官方 SDK 文档后 **4 个被正式命名并实测验证**；
剩下 **0x9520 / 0x9521** 只有 Z7 II 研究文档的语义，其中 0x9520 与实测吻合（高置信），
0x9521 在 D7500 上**未能复现**（所有参数形态都返回 `ParameterNotSupported`）。

## 六个 opcode 的最终结论

| opcode | 官方名（Nikon D7500 Command SDK） | 参数 | 数据方向 | 状态 |
|---|---|---|---|---|
| **0x940D** | **GetPicCtrlDataEx** | P1 PicCtrlItem, P2 DefaultFlag(0=当前/1=默认), P3 ShootingMode(0=拍照/1=影片) | 相机→主机 PicCtrlData | ✅ 实测验证（`[1,0,1]`→“STANDARD”） |
| **0x940E** | **SetPicCtrlDataEx** | P1 PicCtrlItem, P2 ModifiedFlag, P3 FormatType, P4 ShootingMode | 主机→相机 PicCtrlData | 写操作，**未探测** |
| **0x940F** | **DeleteMovieCustomPicCtrl** | P1 CustomPicCtrlItem | 无 | 删除操作，**未探测** |
| **0x9410** | **GetMoviePicCtrlCapability** | P1 PicCtrlItem | 相机→主机 PictureControlCapabilityData | ✅ 实测：21 个合法参数，返回 39 字节 |
| **0x9520** | 文档未收录（仅出现在 OperationsSupported 列表） | 1 参数：**低字节 0x11 启用 / 0x22 关闭**“服务标志”，高 8 位忽略 | — | ✅ 实测吻合（510 个 OK 值） |
| **0x9521** | 文档未收录（仅出现在 OperationsSupported 列表） | P1 必须为 0（Z7 II 研究） | 相机→主机 | ⚠️ D7500 上任何参数形态都 PNS，未复现 |

- 0x940D 实测返回：`01 00 00 53 54 41 4e 44 41 52 44 …` = “STANDARD”（32 字节；`[2,0,1]`→NEUTRAL、`[8,0,1]`→AUTO）。
- 0x9410 合法参数：`1–8`、`0x65–0x68`(101–104)、`0xC9–0xD1`(201–209)；与官方
  `MovieActivePicCtrlItem` 枚举吻合（1 Standard/2 Neutral/3 Vivid/4 Monochrome/5 Portrait/
  6 Landscape/7 Flat/8 Auto；201–209 自定义画面控制 1–9）。
- 0x9520 扫描 0x101–0x10000：510 个 OK 值全为 `(任意高 8 位) | 0x11 或 0x22`，即只看低字节
  （handler 反编译读 `*(char*)(param_2+0x14)`，一致）。
- 0x9521 已扫参数形态：`[x]`0–0x10000、`[x,0]`0–0x100、`[0,x]`0–0x10000、
  `[0,0,x]`0–0x10000、`[0,x,0]`、`[0,0,0,x]`、`[0,x,0,0]`、5 参数、以及“高字节=服务ID”
  假设（`0x9520 [(h<<8)|0x11]` → `0x9521 [h]`）——**全部 PNS/InvalidParameter，无 OK**。

## 其他已确认的事实

### 固件容器（Nikon 传统格式）

`D7500_0112.bin`（**26,055,123 字节**，官方 C 1.12）：

- 0x20 字节头 + **32 个空格**（legacy label）@0x20
- 解密：body 按 256 字节扇区 XOR `T1(256B) ^ (T2[i & 0xFF] ^ T3[(i>>8) & 0xFF])`
  （T1/T2/T3 来自 `key.json`，与 D500 通用；**本仓库不收录该文件**）
- 解密后 body[0x20:]：`{u32 count, u32 dirsize}`，`dirsize = 48 + 32*count`
- 目录项 **32 字节**：`name[16] + BE32 offset + BE32 length`
- **3 个模块**（D500 是 4 个）：

| # | 模块 | 文件偏移 | 长度 |
|---|---|---|---|
| 1 | `a1450_011100.bin` | 0x90 | 1,048,578 (0x100002) |
| 2 | `_wma_ver01.11.00` | 0x100092 | 882,987 (0xD792B) |
| 3 | `b1450_112.bin` | 0x1D79BD | 24,123,366 (0x17017E6) |

- 模块首尾相接，最后到文件末尾前 16 字节 trailer；**每模块 CRC-16/XMODEM**（存于模块末 2 字节）+
  **整包 CRC-16/XMODEM**（trailer）— 本地验证 3/3 + package 通过
- 头部 SHA1 用 K8（`DC73A05066D1868C`）做 keyed hash（`SHA1(decrypted body[0x20:] || K8)`）

### USB / PTP

- USB `04b0:0440`，interface class 6 / subclass 1 / protocol 1（PTP），
  Bulk IN 0x81、Bulk OUT 0x02、Interrupt IN 0x83
- DeviceInfo：Model `D7500`，Serial `<redacted>`，
  DeviceVersion `V1.10`，VendorExtensionID **Microsoft**（`Microsoft.com/DeviceServices: 1.0`）
- **61 个支持操作**（38 个标准 + 15 个数字 vendor + 8 个 0x94xx 等——见
  [docs/04-device-and-probes.md](docs/04-device-and-probes.md)）
- **22 个属性**全读（BatteryLevel=100, ExposureTime=31, FNumber=500 …；厂商 0xD303/0xD406/0xD407）
- **GetVendorPropCodes (0x90CA)** → 436 字节：`u32 count=216` + 216×u16（0xD015…0xD314）；
  对照 libgphoto2 2.5.34：**57/216 有公开名称**
- **GetEventEx (0x941C)** → OK，`Data = 00 00 00 00`（4 字节事件计数 0）

### 反汇编：28 字节分派表

- **地址换算**：b1450 镜像基址 `0x10020000`，即 **file offset = VA − 0x10020000**
- 记录布局（28 字节）：`+0 u16 opcode | +4 attr | +8 ctx | +0xC pre | +0x10 prep | +0x14 exec | +0x18 traversal`
- **6 张选择器表**（VA）：

| 表 | VA | 项数 | 内容 |
|---|---|---|---|
| sel0 | 0x1155870C | 19 | 0x1000–0x1FFF |
| sel1 | 0x1155893C | 43 | 含 0x940D–0x9410、0x941C、0x941D、0x9420 |
| sel2 | 0x11558E0C | 98 | 0xFC01… |
| sel3 | 0x115598E0 | 38 | 0x90E8… |
| sel4 | 0x11559D24 | 11 | 0x9509–0x950F + 0x9407–0x940A（与 Z7 II 表 4 一致） |
| sel5 | 0x11559E74 | 3 | **0x9520, 0x9521, 0x9522** |

- 分派：`FUN_00154ad0`（入口）→ `FUN_00250c16`（选表）→ `FUN_00250c48`（按 28 字节 stride 查表，
  u16 @+0 为 0 时终止）；表指针 globals：`0x10250D98…0x10250DAC`；classifier：`0x276AA6` 等
- 6 个 handler（prep/exec/traversal）：

| op | attr | prep | exec | traversal |
|---|---|---|---|---|
| 0x940D | 1 | 0x1034A273 | 0x1034A2BB | 0x10349EF1 |
| 0x940E | 0 | 0x10270CC1(pre) | 0x1034A8C1/0x1034AE49 | — |
| 0x940F | — | 0x1034A39B | 0x1034A431 | — |
| 0x9410 | 1 | 0x1034A4A7 | 0x1034A4E1 | — |
| 0x9520 | 0 | 0x1030E387 | 0x1030E3B5 | 0x1030E385 |
| 0x9521 | 1 | 0x1030E387 | 0x1030E4DB | 0x1030E385 |

- `+4 attr` 可观察规律：**1 = 数据阶段由相机发出（data in），0 = 无数据/out**
- 完整反编译：`decompiled/`（Ghidra 完整 C，6 个 op 的 handler/子函数）
  + `disassembly/`（radare2 全量 `pdc` 伪 C）——过程见 `docs/10`（中/英）
  （Cortex/Thumb，`ARM:LE:32:Cortex`）

### 0x9520 / 0x9521 的形态

- 两个 handler 都往 **0x10000000** 发跨核消息（`FUN_102FEFCE` / `FUN_102FEE5A` / `FUN_102FEFFA`），
  后者走外部 ROM 区 `0x400333xx`
- 用到的全局都是 **RAM**：`DAT_1030E708=0x20000280`、`DAT_1030E70C=0x406B14DC`、
  `DAT_1030E710=0x1030E38B`（代码）
- `FUN_102FEE5A` 遍历的 **10 回调表指针在 RAM**（`0x405C7EEC`）→ 静态看不到实体名
- 0x9520/0x9521 的 prep 回调 = `return 1`（无校验）；traversal 为空函数
- 官方 SDK 未给这两个 op 写规格（只在 OperationsSupported 里）
- D7500 固件里 `0x9301–0x930A`（Microsoft DeviceServices 操作）**不存在**；那串
  `0x9301..0x9304` 命中是 Thumb 压栈指令，不是操作表

## 目录

```
docs/01-firmware-container.md   固件容器格式 / 解密 / CRC / 模块
docs/02-ptp-dispatch-tables.md  28 字节分派表、6 张选择器、handler 地址
docs/03-opcode-results.md       6 个 opcode 的完整结论 + 证据链
docs/04-device-and-probes.md    DeviceInfo / 61 ops / 22 props / 216 vendor codes
docs/05-safety-and-risk.md      安全门 + 写类 opcode 清单 + 恢复 MTP
docs/06-methodology.md          工具链、Ghidra、ptpy、盲扫与吞吐
docs/07-open-questions.md       未解问题（0x9521、"服务"）
docs/08-timeline.md             时间线
docs/09-official-sdk.md         官方 SDK 获取与发现（不复制原文）
docs/10-disassembly-process.zh.md  完整反汇编过程（中文）
docs/10-disassembly-process.en.md  完整反汇编过程（English）
decompiled/                     Ghidra 完整反编译 C（README 有中/英）+ 逐文件要点
disassembly/                    radare2 全量 pdc 输出（pdc_all/tail/top300）+ pdc 脚本
  ghidra_logs/                  Ghidra batch 日志（本地路径已清洗）
  README.zh.md / README.en.md   目录说明（中/英）
notes/                          原始工作笔记（中文，最详细）
  PTP_VENDOR_SAFETY.md          §1–37 全过程证据与结论
  PTP_RUNTIME.md                真机探测记录
  SCAN_METHODOLOGY.md
  RE_MASTER_INDEX.md            主索引 §百一…§百五十三（139 KB）
data/
  ptp_vendor_prop_codes.csv / ptp_vendor_prop_codes_named.csv  216 个厂商属性码
  ptp_9410/  ptp_940d/           0x9410 / 0x940D 的返回数据（39B / 32B）
  ptp_scan_log/                  大范围扫描日志
  scan_overnight/                0x9521 整夜盲扫 log/state
tools/                           PTP 探测脚本、盲扫脚本、Ghidra 脚本
tools/ghidra/                    DecompileAt2.java（Ghidra 反编译脚本）
```

## 复现要点

1. **驱动**：Zadig 2.9 把相机从 Windows MTP（WUDFWpdMtp）换成 **WinUSB**，然后 ptpy（libusb）直连。
   （恢复 MTP：设备管理器 → D7500 → 更新驱动程序 → 从列表选 “MTP USB 设备”。）
2. **Python 3.11**：`ptpy` 需要补 `collections.Sequence` 等 shim（见 tools/*.py 头部）。
3. **已知 opcode 必须传名字字符串**（否则 `Dataphase operation code missmatch`）。
4. **静态**：Ghidra 12.2 headless + JDK25，处理器 `ARM:LE:32:Cortex`，`-loader-baseAddr 0x10020000`，
   脚本 `tools/ghidra/DecompileAt2.java`。
5. **盲扫**：`tools/overnight_scan.py`（可续跑、自动重连、电量日志）≈ 1050 次/秒。

## 安全 & 边界（重要）

- **Gate 4：不写固件、不刷机。** 全程只做只读 Get 类探测。
- **未发送**：0x940E（Set）、0x940F（Delete）、以及所有 libgphoto2 标为 Write/动作 的 opcode
  （0x9402–0x9406、0x940C、0x941D、0x9420 等）。
- 相机驱动切换过（WinUSB ↔ MTP）多次，均可恢复。
- 本仓库**不包含**：Nikon 固件二进制、Nikon SDK 原件/PDF（其文档带 “Confidential — Do Not Copy”）、
  `key.json`（XOR 表）、任何相机内存 dump。

## 未解 / 已知限制

- **0x9521** 在 D7500 上无法用任何已试参数形态触发 OK（`PNS`/`InvalidParameter`）。
- **“服务”是什么**：Z7 II 文档两处出现“服务标志”语境——**固件更新服务**（F001/F002）与
  **PTP 内层服务表**，无法确定 0x9520/0x9521 指哪个。
- 官方 D7500 SDK（Command 410 页 + MAID3/Type0021）能连机（Type0021Ctrl.exe 实测），
  但**没有“服务”概念**；D7500 也没有 Microsoft DeviceServices 的 0x93xx 操作。
- 继续需要：运行时 RAM（UART0 T-Monitor）、Nikon 内部资料，或能让“服务”真正登记/有数据的运行环境。

## 资料与致谢

**完整致谢名单见 [CREDITS.md](CREDITS.md)**（含 JKWTCN、noahengelking、iampaulc 以及更早的
固件工具链作者 LuoStickmin、WonderLantern、new-Beginner 等）。要点：

- [JKWTCN/z72-qemu](https://github.com/JKWTCN/z72-qemu) — Z7 II 的 PTP 研究（0x9520/0x9521 语义）
- [noahengelking/nikon-d7500-firmware-notes](https://github.com/noahengelking/nikon-d7500-firmware-notes) — D7500 容器/CRC 独立复核
- [iampaulc/nikon-d7500-firmware-tools](https://github.com/iampaulc/nikon-d7500-firmware-tools) — D7500 b1450 的 Ghidra 反编译
- libgphoto2 2.5.34 (`ptp.h`) — 15 个 opcode 中 10 个的公开名称
- Nikon D7500 Command SDK / MAID3 Type0021 文档（经官方申请流程下载，仅引用结论）
- Nikon 官方固件 1.12（Hash 与官网一致）

## 免责声明

本项目仅用于互操作研究/学习，与 Nikon 无关联。所有商标归其所有者。请勿将本仓库内容用于
违反复制/许可法规的用途。
