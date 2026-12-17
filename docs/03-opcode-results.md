# 03 · 6 个厂商 opcode：结论与证据链

## 1. 官方 SDK 命名（D7500 Command API 规格书）

来源：Nikon D7500 Command SDK 里的 410 页 `D7500UsbMtpE_01.pdf`
（经 sdk.nikonimaging.com 官方申请流程下载；本仓库不复制原文）。
操作码表（p.35）+ 各自小节给出：

| op | 官方名 | 小节 | 参数（Operation Parameter） | 数据方向 | Data |
|---|---|---|---|---|---|
| 0x940D | **GetPicCtrlDataEx** | 6.2.2.14 | P1 PicCtrlItem；P2 DefaultFlag（0 当前/1 默认）；P3 ShootingMode（0 拍照/1 影片） | 相机→主机 | PicCtrlData |
| 0x940E | **SetPicCtrlDataEx** | 6.2.2.15 | P1 PicCtrlItem；P2 ModifiedFlag；P3 FormatType；P4 ShootingMode（缺省=拍照） | 主机→相机 | PicCtrlData |
| 0x940F | **DeleteMovieCustomPicCtrl** | 6.2.2.17 | P1 CustomPicCtrlItem（= MovieActivePicCtrlItem） | — | — |
| 0x9410 | **GetMoviePicCtrlCapability** | 6.2.2.19 | P1 PicCtrlItem（= MovieActivePicCtrlItem） | 相机→主机 | PictureControlCapabilityData |

- 错误码说明：`Parameter_Not_Supported` = **所需参数没给全**（这与我们所有“无参数/参数少 → PNS”一致）
- `PicCtrlItem` 枚举（官方 `MovieActivePicCtrlItem` 属性 0xD237，6.5.13.3）：
  1 Standard、2 Neutral、3 Vivid、4 Monochrome、5 Portrait、6 Landscape、7 Flat、8 Auto、
  100 Same as photography setting、201–209 自定义画面控制（1–9）
- 官方未给 0x9520/0x9521 写规格；它们只出现在 **OperationsSupported 列表**（p.385）

## 2. 0x940D · GetPicCtrlDataEx（实测验证）

真机只读探测（`tools/probe_940d_data.py` / `probe_param.py`）：

| 参数 | 结果 |
|---|---|
| `[1]` | ParameterNotSupported |
| `[1,0]` / `[1,1]` | ParameterNotSupported |
| `[1,0,0]` | ParameterNotSupported（拍照模式不支持 Ex 版） |
| **`[1,0,1]`** | **OK**，32 字节 → `01 00 00 "STANDARD" …` |
| **`[1,1,1]`** | **OK**（默认值） |
| **`[2,0,1]`** | **OK** → `"NEUTRAL"` |
| **`[8,0,1]`** | **OK** → `"AUTO"` |
| `[0,0,1]` | InvalidParameter |
| `[1,1,0]` / `[0,1,0]` | ParameterNotSupported |

→ 与官方“3 个参数、ShootingMode=1 走影片菜单”完全吻合。
数据（32 字节）保存在 `data/ptp_940d/`（`p1_0_1.bin` 等）。

## 3. 0x9410 · GetMoviePicCtrlCapability（实测）

- 参数 1 = PicCtrlItem；扫描 `0..0x10000`：合法值 **21 个**：
  1–8、0x65–0x68（101–104）、0xC9–0xD1（201–209）
- 每个合法值返回 **39 字节**（0x27）的数据；`param=4`（Monochrome）时全 0（该模式下无能力位）
- 数据保存在 `data/ptp_9410/`：`p1.bin … p8.bin`、`p0065.bin …`、`p00c9.bin …`
- 21 个 ID 与 0x940D 引用的表 `0x115936F0` 一致（21 项）
- 官方枚举吻合（1–8 = Standard…Auto；201–209 = 自定义 1–9）；0x65–0x68 对应 101–104
  （文档值表里是 100=Same as photography，D7500 实测接受 101–104 → 实现略有出入，待定）

## 4. 0x9520（高置信）

- Z7 II 研究（JKWTCN/z72-qemu）：一个参数；低字节 **0x11 启用、0x22 关闭**“服务标志”，
  并调用对应“登记/撤销”入口；其他值 → 201D
- D7500 实测：
  - `[0x11]` OK、`[0x22]` OK、`[0x11,0]`/`[0x22,0]` OK
  - 其他（0xD015、0x5001…）→ InvalidParameter
  - 扫描 0x101–0x10000：**510 个 OK**，全为 `(任意高 8 位) | 0x11 或 0x22`
    → **只看低字节**（handler 读 `*(char*)(param_2+0x14)` 一致）
  - 测试“高字节 = 服务 ID”：`0x9520 [(h<<8)|0x11]` 启用后 `0x9521 [h]`
    → h=0 PNS、h=1..255 InvalidParameter（不成立）
- handler 发跨核消息到 0x10000000（外部 ROM 0x400333xx）

## 5. 0x9521（中置信，D7500 未复现）

- Z7 II：**P1 必须为零**；查询“服务数据块”，按运行状态选两个构造函数之一
- D7500 实测（启用 0x9520(0x11) 后）：**全部 PNS/InvalidParameter**：

| 形态 | 范围/结果 |
|---|---|
| `[x]` | 0 → PNS；1..0x10000 → InvalidParameter |
| `[x,0]` | 0 → PNS；1..0x100 → InvalidParameter |
| `[0,x]` | 0..0x100（+ 0x80..0x10000）全 PNS |
| `[0,0,x]` | 0..0x10000 全 PNS（65,537 个） |
| `[0,x,0]` | 0..0x100 全 PNS |
| `[x,0,0]` | 0 → PNS；其余 InvalidParameter |
| `[0,0,0,x]`、`[0,x,0,0]` | 0..0x100 全 PNS |
| 5 参数 `[0,0,0,0,0]` 等 | PNS（首参非 0 → InvalidParameter） |
| 高字节=服务ID 假设 | 失败 |

→ **判断**：参数形式大概率不是瓶颈（P1=0 与 Z7II 一致），更像**运行状态**问题：
“服务数据块”不存在。需要让“服务”真正登记/有数据（目前没想到方法）。
**整夜盲扫**正在跑 `[0,x]`（吞吐约 1000–1050 次/秒；`x=0x10001 → 0xFFFFFFFF` 估算约 49 天）。
- 19:23:26 启动，20:57:12 在 x=0x5213C8 处 USB 掉线（Pipe error），已扫约 5.31M、0 命中；
- 22:02 重启（带电量监控），从 0x520631 续跑；到 22:04 相机不在 USB，脚本重试等待。

## 6. 同批的其他 op（不是未知项，但相关）

- 0x941C **GetEventEx**：0 参数 → OK，`Data=00000000`（4 字节事件计数）
- 0x90CA **GetVendorPropCodes**：0 参数 → OK，436 字节（count=216）
- 0x940E / 0x940F：官方为 **Set / Delete**，**未探测**
- 0x9402–0x9406、0x940C、0x941D、0x9420：libgphoto2 名称里是 Write/动作，**未探测**

## 7. 置信度

| 判断 | 置信度 | 依据 |
|---|---|---|
| 0x940D GetPicCtrlDataEx 及 3 参数 | **高** | 官方 SDK 文档 + 真机 32 字节 “STANDARD”/“NEUTRAL”/“AUTO” |
| 0x940E SetPicCtrlDataEx | **高** | 官方 SDK 文档（未实测，写） |
| 0x940F DeleteMovieCustomPicCtrl | **高** | 官方 SDK 文档（未实测，写） |
| 0x9410 GetMoviePicCtrlCapability | **高** | 官方 SDK + 21 参数/39 字节实测 |
| 0x9520 服务标志开关 | **高**（语义） | Z7 II 文档 + D7500 510 个值 + handler 只取低字节 |
| 0x9521 服务数据块查询 | **中** | 仅 Z7 II 文档；D7500 行为不吻合 |
| “服务”指什么 | **未定** | 跨核/ROM；候选见 docs/07 |

## 8. 证据文件

- 真机探测：`notes/PTP_RUNTIME.md` 和 `notes/PTP_VENDOR_SAFETY.md`（§1–37）
- 数据：`data/ptp_940d/`、`data/ptp_9410/`、`data/ptp_scan_log/`
- 脚本：`tools/probe_*.py`、`tools/blind_*.py`
- 反编译：`tools/ghidra/v6_*.c`
