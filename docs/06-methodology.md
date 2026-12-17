# 06 · 方法 / 工具链

## 1. 固件容器

- `tools/inspect_fw.py`：
  - `load_key("key.json")` → T1/T2/T3
  - `decrypt(raw, t1,t2,t3)`：256 字节扇区 XOR
  - `analyse()`：校验 0x20 空格标签、解析目录、模块 CRC、整包 CRC、SHA-1 头
- 输出示例：

```
===== official_D7500_0112.bin  (26,055,123 bytes)
  space-label @0x20: legacy OK
  module count=3 dirsize=144 (expect 144)
    [1] a1450_011100.bin  off=0x00000090 len=0x00100002 (1,048,578)
    [2] _wma_ver01.11.00  off=0x00100092 len=0x000d792b (882,987)
    [3] b1450_112.bin     off=0x001d79bd len=0x017017e6 (24,123,366)
  extents chain cleanly to the 16-byte trailer
  module CRCs passing: 3/3   package CRC: OK
```

## 2. Ghidra 静态分析

- Ghidra 12.2 + JDK25；`analyzeHeadless`（batch）
- 处理器：`ARM:LE:32:Cortex`（Thumb 代码必须用 Cortex 语言，不能 ARM）
- 装载基址：`-loader-baseAddr 0x10020000`
- 脚本：`tools/ghidra/DecompileAt2.java`（按地址反编译，输出到指定 C 文件）
- 输出：`tools/ghidra/v6_handlers_t.c`、`v6_subs.c`、`v6_an.c`、`v6_svc.c`、`v6_prep.c`
- 环境注意：AppData/TEMP 需重定向（权限）；Ghidra 要求 JDK 25+

典型命令（PowerShell，节选）：

```powershell
$env:JAVA_HOME = 'C:\...\jdk-25'
& $gh $proj V6 -import b1450_112_bin.bin -processor 'ARM:LE:32:Cortex' `
  -loader-baseAddr 0x10020000 -analysisTimeoutPerFile 2400 `
  -scriptPath $sp -postScript DecompileAt2.java $out 0x1030E3B4 0x1030E4DA
```

## 3. PTP（真机）

- 前置：Zadig 切 WinUSB；Python 3.11 + ptpy + pyusb + libusb-package
- 连接模式：

```python
import collections, collections.abc, os
for n in ("Sequence","Mapping","MutableMapping","Iterable","Callable","Set","MutableSet","Hashable"):
    if not hasattr(collections, n): setattr(collections, n, getattr(collections.abc, n))
import libusb_package
dll = libusb_package.find_library("libusb-1.0"); os.add_dll_directory(os.path.dirname(dll))
import usb.core, ptpy
be = libusb_package.get_libusb1_backend()
dev = usb.core.find(idVendor=0x04B0, idProduct=0x0440, backend=be)
cam = ptpy.ptpy_factory(ptpy.USB, extension=ptpy.Nikon)(device=dev)
with cam.session():
    ...
```

- 已知 opcode 用**名字字符串**；未知厂商 op 用 `Container(OperationCode=int, ...)`
- 探测脚本分两类：
  - `probe_param.py`：单次；打印 ResponseCode 与 Data 头
  - `ptp_scan.py`：批量区间扫描，只打印 OK/异常（`--op --range/--start --end --values --params`）
- 吞吐：带健康检查 ~300 次/秒；`overnight_scan.py` 去掉逐次健康检查后 **~1000–1050 次/秒**

## 4. 盲扫（0x9521）

`tools/overnight_scan.py` 设计：

- 参数：`--op 0x9521 --params "0,p" --start 0x10001 --end 0xFFFFFFFF --tag 9521_0p`
- 状态文件 `<tag>.state`：每 5000 次写当前 x，可断点续跑
- 日志 `<tag>.log`：每 5000 次一行（x/总数/速率/ETA）
- 命中文件 `<tag>.hits`：任何非 `ParameterNotSupported`/`InvalidParameter` 的返回立即写入
- 异常自动重连（关闭会话 → 重新 connect → **同一 x** 重试）
- 电量：连上后每 180s 读 `BatteryLevel` 写 `data/scan_overnight/battery.log`

实测（2026-12-17 19:23–20:57）：约 944 次/秒，94 分钟扫了约 5.31M 个值，
在 x=0x5213C8 处 USB 掉线（Pipe error）。**0 命中**。
22:02 重启（带电量监控）从 0x520631 续跑；22:04 时相机仍不在 USB，脚本每 3s 重试。

## 5. 其他工具

| 工具 | 用途 |
|---|---|
| `tools/shell_probe.ps1` | 通过 Shell COM 枚举 MTP 设备/存储（验证 MTP 驱动状态） |
| `tools/run_type0021.py` / `run_type0021b.py` | 用管道驱动 Nikon 官方 `Type0021Ctrl.exe`（SDK 连机验证） |
| `tools/bench_9521.py` | 原始吞吐测量 |
| `tools/blind_9520.py` | 0x9520 参数 0x101–0x10000 扫描（发现低字节规律） |
| `tools/serviceid_9520_9521.py` | “高字节 = 服务ID” 假设验证 |
| `tools/scan_9521_shapes.py`、`blind_9521_*.py` | 0x9521 各种参数形态扫描 |
| `tools/probe_service_enable.py` | 0x9520 启用后再测 0x9521 |

## 6. 网络资料获取

- GitHub raw（JKWTCN/z72-qemu）：`research/z7ii/*.md` 111 篇
- Nikon SDK 网站：`sdk.nikonimaging.com` 申请流程（通过 VPN 节点后可用）
- 官方固件：`downloadcenter.nikonimglib.com`

## 7. 经验教训（踩坑）

- ptpy 名字/整数不匹配 → `Dataphase operation code missmatch`
- **地址换算最开始的 base 是错的**（以为 0x10000000）→ 表读出全 0；后改正为 0x10020000
- Thumb 必须用 Cortex 语言，否则 "bad instruction data"
- 早期“静态空间已穷尽”的断言**撤回**：后续才发现 28 字节分派表
- 早期“12 字节 handler 表”推断**撤回**（未证实）
