# D7500 USB/PTP 厂商 opcode —— 安全分级表（更新：外部资料 + 真机只读探测）

日期：2026-12-17　来源：真机 DeviceInfo、libgphoto2 2.5.34 `ptp.h`、b1450 静态。
**只读：仅对已确认 Get 类的 0x941C 发过一次探测。**

## 一、15 个数字 opcode 的公开名称（libgphoto2 2.5.34）

来源：Debian sources `libgphoto2 2.5.34-2` → `camlibs/ptp2/ptp.h`

| opcode | libgphoto2 名称 | 类别 | 说明 |
|---|---|---|---|
| 0x9402 | `PTP_OC_NIKON_StartSpotWb` | **Write/动作** | 启动点白平衡 |
| 0x9403 | `EndSpotWb` | **Write/动作** | |
| 0x9404 | `ChangeSpotWbArea` | **Write/动作** | |
| 0x9405 | `MeasureSpotWb` | **Write/动作** | |
| 0x9406 | `EndSpotWbResultDisp` | **Write/动作** | |
| 0x940C | `CancelImagesInSDRAM` | **Write/动作** | 取消 SDRAM 里的照片 |
| 0x940D–0x9410 | **未见于 libgphoto2** | Unknown | 4 个 |
| 0x941C | **`PTP_OC_NIKON_GetEventEx`** | **Read（data in）** | 多参数事件查询 |
| 0x941D | `MirrorUpCancel` | **Write/动作** | |
| 0x9420 | `SaveCameraSetting` | **Write/动作** | 存设置 |
| 0x9520、0x9521 | **未见于 libgphoto2** | Unknown | 2 个 |

另：`0x9400 = GetPartialObjectHiSpeed`、`0x9504 = GetDevicePropEx`（设备列表里已按名字给出）。

## 二、只读探测结果

| 操作 | 参数 | 返回 |
|---|---|---|
| **0x941C GetEventEx** | 0 个 | `ResponseCode=OK`，`Data = 00 00 00 00`（4 字节，事件计数 0），无额外参数 |

→ 证实：0x941C 纯读，返回事件计数（当前无事件）。
→ 其余 Write/动作 类与 Unknown 类**一律未发**。

## 三、与固件静态的对照

- 12 字节表 `{u32 op, u32 p1, u32 p2}`：
  - `0x10869104`：0x9520、0x9521、0x9527、0x9528、0x9529（表前 ASCII `SEND `）
  - `0x1128B0C4`：0x9509–0x950F
- 表项 p1/p2 指向共享函数内部（Thumb）：0x1014691E（组包器）、0x1024D524/0x1024D764（解析器）
- 无 bl 调用者 → 表间接调用；表基址无字面量引用（运行时 RAM）
- `0x940D–0x9410`、`0x9520/0x9521` 的 handler 仍**未定位**

## 四、升级后的结论

1. **15 个里 1 个确认只读（0x941C），且已成功探测**；10 个为写/动作类（不发）；4 个 Unknown。
2. 写/动作类中 `0x9420 SaveCameraSetting`、`0x940C CancelImagesInSDRAM` 等有明显副作用，**严禁发送**。
3. 0x94xx 的 handler 仍未定位（可能走 Microsoft MTP 扩展层）。

## 五、置信度

| 判断 | 置信度 |
|---|---|
| 15 个 opcode 中 10 个的名字（libgphoto2） | **高**（上游源码定义） |
| 0x941C 为 Get 且返回 4 字节计数 | **高**（真机返回） |
| 0x940D–0x9410、0x9520/0x9521 仍 Unknown | **高** |
| 0x94xx handler 未定位 | **高** |

## 六、未知 opcode 无参数探测（2026-12-17，用户批准后）

用户批准："1这种卡住能重启恢复的一律同意"。逐个发送，每次发完做健康检查。

| opcode | 返回 | 相机状态 |
|---|---|---|
| 0x9520 | `ParameterNotSupported` | 正常 |
| 0x9521 | `ParameterNotSupported` | 正常 |
| 0x940D | `ParameterNotSupported` | 正常 |
| 0x940E | **USB 超时**（两次） | 连接坏 → **重新连接即恢复** |
| 0x940F | `ParameterNotSupported` | 正常 |
| 0x9410 | `ParameterNotSupported` | 正常 |

### 结论

- 这 6 个 opcode **都是相机认识的**（不是 "Not Supported/Invalid Device"），
  返回 `ParameterNotSupported` 说明**它们需要参数**（我们发的是无参数）。
- `0x940E` 无参数时会让 PTP 通道卡住（疑似等待数据/参数阶段）；**拔电重启或重连即恢复**；
  本机两次都是"重新连接后 `GetDeviceInfo` 正常"。
- 仍**不知道**这 6 个的参数个数/含义，也不知道是读还是写。

### 下一步（需要批准）

对 0x940D/0x940F/0x9410/0x9520/0x9521 发**带 1 个参数**的探测（例如参数 0/1）。
风险：可能触发动作或改设置（不一定重启能恢复），因此**先说明风险再等批准**。
0x940E 暂不碰（已知会卡）。

## 七、带参数探测（2026-12-17，goal-5b6c947c）

### 对照实验

| 发送 | 返回 |
|---|---|
| `0x9999`（伪造 opcode） | **OperationNotSupported** |
| `0x9504 GetDevicePropEx` + 属性码 0xD015 | **OperationNotSupported**（该 op 不在 61 个支持操作里） |
| 6 个未知 op（无参数 / [0] / [0,0]） | **ParameterNotSupported** |

→ 6 个 op 是**被识别的**，不是 Not Supported；问题在参数。

### 带参数

| 发送 | 返回 |
|---|---|
| `0x9520` + [0xD015] | **InvalidParameter**（不同！） |
| `0x9520` + [0xD015, 0] | InvalidParameter |
| `0x9520` + [0xD015, 1] | ParameterNotSupported |
| `0x9520` + [0, 0xD015] | ParameterNotSupported |
| `0x9520` + [0xD015, 0xD015] | ParameterNotSupported |

健康检查全程 OK（无卡顿）。

### 解读（待证）

- 0xD015 这个值让响应从 `ParameterNotSupported` 变成 `InvalidParameter` → **它接近“有效参数域”**
- 但 `[0xD015, 0/1]` 一换第二参又变回 ParameterNotSupported → 参数个数/含义还未对
- 猜测：某个 op 用 **(属性码, 第二参数枚举)**；第二参数合法的值未知
- 0x940E 仍未碰（无参数会卡）

### 下一步

继续静态找“这两个 op 的参数形状”（或许在 MTP 层的属性读/写封装里）；或有限枚举第二参数（0..N）直到不是 ParameterNotSupported/InvalidParameter。

## 八、参数扫描（2026-12-17，goal-5b6c947c Round 1）

### 0x9520（1 个参数）

- 参数 1..0x20 中，**仅 `0x11` 返回 `OK`**；其余全部 `InvalidParameter`
- `0x11` → `ResponseCode=OK`，**无数据、无返回参数**
- 重复一次仍 `OK`
- 之后重读 22 个属性：值全部未变（除 DateTime）；`GetEventEx` 仍为 4 字节 0

### 0x9521（1 个参数）

- 参数 1..0x20 全部 `InvalidParameter`

### 更新后的认识

- `0x9520` 的参数是一个**小的枚举**（已知 0x11 合法）
- 合法值 0x11 执行成功但**无可见输出**；是动作还是值查询还无法判断
- 属性值未变 → 至少不是改这 22 个属性

## 九、0x9410 是第一个有数据的未知 op（2026-12-17，goal-5b6c947c Round 2）

### 扫描结果

| op | 参数范围 | 结果 |
|---|---|---|
| 0x9520 | 0x21–0x100 | 仅 **0x22** 另为 OK（连同 0x11，共 2 个合法值）；其余 InvalidParameter |
| 0x9520 | 0x33–0xFF 重复位 | 全 InvalidParameter |
| 0x9521 | 0–0x100 | **无 OK** |
| 0x940D | 0–0x40 | 无 OK |
| 0x940F | 0–0x40 | 无 OK |
| **0x9410** | 0–0x40 | **参数 1–8 返回 OK + 39 字节数据** |

### 0x9410 数据（长度 39，8 组）

- param 4 = 39 字节**全 0**
- param 1/3/5/6/8 有相似结构（`01808100 81808180 …`）
- param 2/7 大部分 0

已保存：`d7500/ptp_9410/p1.bin … p8.bin`（每 39 字节）

**判读（未定）**：参数像 1–8 的索引，返回每项的结构化数据 —— 可能是某种"能力/预置/配置"表；
39 字节可能是定长记录。尚无公开资料命名 0x9410。

### 本轮无卡顿

全部探测健康检查通过，无超时；0x940E 仍未碰。

## 十、0x9410 参数集合扩大；0x940D/0x940F 无进展（2026-12-17 Round 3）

### 0x9410 合法参数（0–0x100 全扫）

| 参数 | 结果 | 数据 |
|---|---|---|
| 1–8 | OK | 39 字节（多为非零结构） |
| **0x65–0x68** | OK | 39 字节，**全 0** |
| **0xC9–0xD1** | OK | 39 字节，**全 0** |
| 其他 | InvalidParameter | — |

（0x41–0x100 扫描在 0x65–0x68、0xC9–0xD1 命中 13 个；0–0x100 合计合法 21 个）

### 0x940D / 0x940F

| op | 参数 0–0x100 | 参数 0x5001/0xD015 等 | 2 参数 |
|---|---|---|---|
| 0x940D | 无 OK | **ParameterNotSupported** | ParameterNotSupported |
| 0x940F | 无 OK | **InvalidParameter** | — |

- 0x940D 对大参数（0x5001 等）返回 ParameterNotSupported，对小参数返回 InvalidParameter → **参数值域不同**，但尚未命中合法值
- 0x940F 对大小参数都 InvalidParameter

### 状态

健康检查全 OK，无卡顿；0x940E 仍未碰。

## 十一、0x9410 数据结构 & 0x940D 扩展扫描（2026-12-17 Round 4）

### 0x9410 的 39 字节数据（全部 8 组）

- p1/p3/p5/p6/p8 以 `01 80 81 00 81 80 81 80 00` 开头，之后成对的小端 16 位（如 `08 04 f8 00 fc 00 ...`）
- p2/p7 以 `01 00 81 00 81 80 81 80 00` 开头，其余多为 0
- p4 = 全 0
- 0x65–0x68、0xC9–0xD1 返回同样长度的**全 0**记录
- 判读：像"按索引/ID 取一个 39 字节的定长配置记录"；具体结构未定

### 0x940D 更多扫描

- 单参数 0x101–0x400：**无 OK**
- 2 参数小组合（0/1/2/3/0x11 两两）：大多数 `ParameterNotSupported`
  - 4 个组合（[0,3] [1,1] [3,0] [17,2]）导致**探测进程异常退出**（日志无记录）
  - 之后相机仍正常（重试 `get_device_info` 成功）
- 变化：0x940D 小参数→InvalidParameter，大参数→ParameterNotSupported

### 状态

无卡死；0x940E 仍未碰。

## 十二、外部旁证（2026-12-17 Round 5）

- 固件里搜不到 0x9410 那 39 字节数据的默认副本（`018081008180818000`）→ 数据是运行时生成的
- 网上无 0x9410 的公开名称
- gphoto-devel 线程（Nikon Z6 II，2022-12）的调试日志里，Z6 II 的 DeviceInfo 也列出
  `0x9520 0x9521 0x9522 0x9523 0x9527 0x9528 0x9529 0x952a 0x9530–0x9535`，全部标
  `Unknown PTP_OC` —— 说明这批 0x95xx 是近期 Nikon 机型共有的未公开操作，上游同样没有名字
- 该日志同时演示了 `0x941C GetEventEx` 的用法：发 0x941C（无参数）→ 返回事件列表（如 code 0x4006、param 0x501c）

## 十三、0x9520 双参数（2026-12-17 Round 6）

| 发送 | 返回 |
|---|---|
| 0x9520 [0x11, 0] | **OK** |
| 0x9520 [0x22, 0] | **OK** |
| 0x9520 [0x11, 1] / [0x22, 1] / [0x11, 255] / [0x11, 0x11] | ParameterNotSupported（[0x11,0x11] 时进程异常退出） |
| 0x9521 [0x11, 0] / [0x22, 0] / [1, 0] | InvalidParameter |
| 0x9521 [0x11, 1] / [0x22, 1] | ParameterNotSupported（[0x22,1] 进程异常退出） |

→ 0x9520 接受 (0x11 或 0x22, 0) 两个参数 → 第二参数为 0 才 OK；
→ 0x9521 仍无合法参数；
→ 试探中仍有少数组合让探测进程异常退出（但相机都能重连恢复）。

## 十四、0x9520 与标准属性码（2026-12-17 Round 7）

| 发送 | 返回 |
|---|---|
| 0x9520 [0x5001]/[0x5003]/[0x5005]/[0x5011]、[0x5001,0] | InvalidParameter |
| 0x9520 [0x5010]、[0x5003,0] | 进程异常退出（无响应，相机可重连） |

→ 0x9520 的 0x11/0x22 不是标准 PTP 属性码；参数含义仍未知。

### 目前对 6 个未知 op 的“参数域”总结

| op | 已知合法参数 | 输出 |
|---|---|---|
| 0x940D | 未找到（小参 InvalidParameter，大参 ParameterNotSupported） | — |
| 0x940E | 未碰（无参卡通道） | — |
| 0x940F | 未找到（全 InvalidParameter） | — |
| 0x9410 | **1–8、0x65–0x68、0xC9–0xD1** | 39 字节数据 |
| 0x9520 | **(0x11, 0) / (0x22, 0)**，单参 0x11/0x22 亦可 | 无 |
| 0x9521 | 未找到 | — |

注：探测中偶发“进程异常退出”（USB 层问题或相机端未回包），相机每次都能重连恢复。

## 十五、外部再排查（2026-12-17 Round 8）

- Microsoft **MTP Device Services Extension Specification**（2010-03-10）：
  操作码是 **0x9301–0x930A**（不是 0x94xx/0x95xx）→ 与我们的 6 个未知 op 无关
- 固件字符串里搜不到任何 PTP 操作名（PTP_OC / GetEvent / LiveView / SpotWb / DeviceProp / EventEx 均 0 命中）
  → 固件不保存操作名表，无法靠名称反查

## 十六、0x940F / 0x9521 扩展扫描与 0x940F 双参数（2026-12-17 Round 9）

- `0x940F`、`0x9521` 单参数 0x101–0x400：**无 OK**
- `0x940F` 双参数（a ∈ {0,1,2,3,0x11,0x22} × b ∈ {0,1,2,3}）：
  - `[0,0]` → ParameterNotSupported
  - `[a>0, 0]` → **InvalidParameter**
  - `[*, 1..3]` → 大多 ParameterNotSupported
  - 个别组合（[0,2] [1,1] [3,3] [17,2]）无响应（进程异常退出，相机可重连）
- 现象与 0x9520 类似（都是 ParameterNotSupported↔InvalidParameter 来回），仍未命中 OK

### 目前仍未知

0x940D、0x940F、0x9521 的合法参数与语义；0x940E 的（无参数会卡）；0x9410 的 39 字节结构含义；0x9520 的 0x11/0x22 含义。

## 十七、GitHub 研究资料（Z7 II）给出的语义（2026-12-17）

来源：GitHub 仓库 **JKWTCN/z72-qemu**（Nikon Z7 II C 1.70 固件研究）
`research/z7ii/ptp_operations.md`、`ptp_dispatch.md`、`ptp_service.md`

### 0x9520 / 0x9521 语义（Z7 II C1.70 固件）

| opcode | 文档描述 |
|---|---|
| **0x9520** | 一个参数；**低字节 0x11 启用、0x22 关闭“服务标志”**，并调用对应的登记/撤销入口；其他值返回 201D（= InvalidParameter） |
| **0x9521** | **P1 必须为零**；查询“服务数据块”，按运行状态选择两个构造函数之一 |

**与 D7500 探测的对照**

- 0x9520：`0x11` / `0x22` → OK，其它值 → InvalidParameter（201D）——**完全吻合**
- 0x9521：`[0]` → ParameterNotSupported；在 `0x9520(0x11)` 启用服务标志后重试仍 ParameterNotSupported
  —— 与 Z7 II 的“P1 必须为零”不符，**D7500 可能有差异或还需要别的状态**

### Z7 II 的分派表（供参考）

- 顶层分派器 `0x10463D70`；线性查找 `0x10478EF6`；**每条记录 0x1C（28）字节**：
  `+0x00 操作码(低16位,0结束)、+0x04 属性、+0x08 回调上下文、+0x0C 可选前置回调、+0x10 命令准备、+0x14 执行、+0x18 表遍历`
- 8 张表共 161 条（表选择 0..8）
- “表 4”的操作码为 `0x9509–0x950F`、`0x9407–0x940A`（普通包检查即被拒，返回 2005）
- `0x90CA GetVendorPropCodes` 在 Z7 II 返回 522 字节 / 259 码；**D7500 是 436 字节 / 216 码** → 列表按机型不同
- Z7 II 的操作表里有 `0x9411`（三参数事件回报），D7500 没有；D7500 有 `0x9410`，Z7 II 无

### D7500 的对比观察

D7500 我们找到的表是 **12 字节 `{u32 op, u32 p1, u32 p2}`**（0x10869104 / 0x1128B0C4），不是 Z7 II 的 28 字节结构
→ 两代平台记录格式不同，Z7 II 的 28 字节表扫描在 D7500 上是 0 命中（都是误报）

### 对 6 个未知 op 的覆盖

- 0x9520 ✅（Z7 II 语义，与 D7500 实测吻合）
- 0x9521 ✅ 部分（有语义描述，对不上 D7500 的 P1=0 行为）
- 0x940D、0x940E、0x940F、0x9410 ❌ Z7 II 文档里没有（Z7 II ops 列表里也没有这四个）

## 十八、用 ptp_scan.py 大范围扫描（2026-12-17 Round 2）

| opcode | 范围 | 结果 |
|---|---|---|
| 0x940D | 0–0x10000 | 0–0x100 → InvalidParameter；0x101–0x10000 → **ParameterNotSupported**；无 OK |
| 0x940F | 0–0x10000 | 0 → ParameterNotSupported；1–0x10000 → InvalidParameter；无 OK |
| 0x9521 | 0–0x10000 | 0 → ParameterNotSupported；1–0x10000 → InvalidParameter；无 OK |
| 0x940E | [0] | 仍超时（与无参数一样）；重连恢复 |

结论：0x940D/0x940F/0x9521 在单参数 0–0x10000 内**没有合法值**。
0x940F/0x9521 对 0 的返回码特殊（ParameterNotSupported），可能“缺第二个参数”。

日志：`d7500/ptp_scan_log/940d_p.log`、`940f_p.log`、`9521_p.log`

## 十九、多参数扫描 + 新发现的 D7500 专项仓库（2026-12-17 Round 3）

### 双参数/多参数

| 发送 | 结果 |
|---|---|
| 0x940F [p,0] 0–0x100 | 仅 p=0 → ParameterNotSupported；其余 InvalidParameter |
| 0x940F [0,p] 0–0x100 | 全部 ParameterNotSupported |
| 0x9521 [p,0] 0–0x100 | 同 0x940F |
| 0x9521 [0,p] 0–0x100 | 全部 ParameterNotSupported |
| 0x940F/0x9521 [0,0,0] [0,0,1] [1,0,0] [0,0,0,0] | ParameterNotSupported / InvalidParameter |

→ 参数组合仍无 OK。

### GitHub 新增：两个 D7500 专项仓库

1. **noahengelking/nikon-d7500-firmware-notes**
   - 容器、CRC16/XMODEM、K8、重封装（1.13 候选通过所有 CRC 与摘要）、EXPEED 5 特性差异
   - USB/PTP 一节：**只读 PTP 会话确认“测试机”报告 D7500、固件 V1.12、640x424 RGB 预览**（自己有一台可跑改过的固件）
   - 无 opcode 语义
2. **iampaulc/nikon-d7500-firmware-tools**
   - D7500 `b1450_112` 的 Ghidra 12.2 反编译（15,273 函数）+ functions_index（1,454 个非 FUN 名，基本是 thunk）
   - 无 opcode 语义

日志：`d7500/ptp_scan_log/940f_p_0.log`、`940f_0_p.log`、`9521_p_0.log`、`9521_0_p.log`

## 二十、找到 D7500 的 opcode 分类器与分派选择逻辑（2026-12-17 Round 4）

（来自 iampaulc 的 Ghidra 反编译；地址为模块偏移，加载基址 0x10000000）

### 分类函数（判定 opcode 属于哪个范围）

| 函数 | 判定 |
|---|---|
| `0x276aa6` | `op >> 12 == 1` → 0x1000–0x1FFF（标准 PTP） |
| `0x276ab6` | `op - 0x92E0 < 0x20` → 0x92E0–0x92FF |
| `0x276ac8` | `(op & 0xF000)==0xF000` 或 `(op & 0xFF00)-0x9C00 < 0x201` |
| `0x276ae8` | `op >> 8 == 0x91` → 0x91xx |
| `0x276af8` | `op - 0x9520 < 10` → **0x9520–0x9529** |
| `0x276b0a` | `op-0x9407 < 4` 或 `op-0x9509 < 7` → **0x9407–0x940A / 0x9509–0x950F** |
| `0x276b24` | `op-0x90E8 < 0x17` 或 `op-0x9350 < 0xAF` 或 `op-0x9350==0xC1` |
| `0x276b42` | 以上都不命中且 `op>>12 == 9` → 其余 0x9xxx |

### 选择器（`FUN_00154ad0`）

`FUN_00154ad0(opcode)` 依次调用分类函数，决定表选择值：

| 选择值 | 范围 | 表指针全局（VA） | 值 |
|---|---|---|---|
| 0 | 0x1000–0x1FFF | `0x10250d98` | 0x1155870C |
| 1 | 0x9xxx 其余 | `0x10250d9c` | 0x1155893C |
| 2 | 0xFxxx / 0x9C00–0x9E00 | `0x10250da0` | 0x11558E0C |
| 3 | 0x9407–0x940A、0x9509–0x950F | `0x10250da4` | 0x115598E0 |
| **4** | **0x9520–0x9529** | `0x10250da8` | **0x11559D24** |
| 5 | 0x92E0–0x92FF | `0x10250dac` | 0x11559E74 |
| 7 | = 表5 + 0x70 | | |

`FUN_00250c16(selector)` 返回表指针；`FUN_00250c48(table, opcode)`：
**每条记录 0xE 个 ushort = 28 字节**，`+0` 为 u16 操作码（0 = 结束），命中返回记录指针。

### 注意

- **28 字节步长与 Z7 II 文档一致**（Z7II：每条 0x1C 字节）
- 但按 `0x11559D24` 读取的镜像数据**不是合法操作码表**（首 u16 = 0）→ 说明这些表
  在运行时可能被**重定位/重建**（指针是运行时地址），或该指针需再解一层
- 之前发现的 **12 字节表 `0x10869104`**（0x9520/21/27/28/29）与选择器 4 的范围**完全吻合**
  → 很可能就是选择器 4 的 handler 表（{op, p1, p2}，p1/p2 落在 0x1014691E 函数内）- 
  但这与 "28 字节" 的说法冲突，待确认

## 二十一、28 字节分派表 + 6 个 op 的 handler 指针（2026-12-17 Round 5）

### 基址修正（重要）

`文件偏移 = VA − 0x10020000`（不是 0x10000000）。
验证：`0x1155870C − 0x10020000 = 0x153870C` 正是以 0x1001、0x1002… 开头的标准表。

### 选择器表

| sel | 表 VA | 项数 | 首项 |
|---|---|---|---|
| 0 | 0x1155870C | 19 | 0x1001…（标准） |
| 1 | 0x1155893C | 43 | 0x90C0…（含 **0x940D–0x9410**、0x941C、0x941D、0x9420） |
| 2 | 0x11558E0C | 98 | 0xFC01… |
| 3 | 0x115598E0 | 38 | 0x90E8… |
| 4 | 0x11559D24 | 11 | 0x9509–0x950F、0x9407–0x940A |
| 5 | 0x11559E74 | 3 | **0x9520、0x9521、0x9522** |

记录 = 28 字节：`+0 opcode(u16)`, `+4 attr`, `+8 ctx`, `+C pre`, `+10 prep`, `+14 exec`, `+18 traversal`。

### 6 个 op 的回调地址

| op | attr | prep | exec | traversal |
|---|---|---|---|---|
| 0x940D | 1 | 0x1034A273 | **0x1034A2BB** | 0x10349EF1 |
| 0x940E | 0 | 0x1034A8C1 | **0x1034AE49** | — |
| 0x940F | 0 | 0x1034A39B | **0x1034A431** | — |
| 0x9410 | 1 | 0x1034A4A7 | **0x1034A4E1** | — |
| 0x9520 | 0 | 0x1030E387 | **0x1030E3B5** | 0x1030E385 |
| 0x9521 | 1 | 0x1030E387 | **0x1030E4DB** | 0x1030E385 |

## 二十二、handler 反编译（Cortex/Thumb，`mods/v6_handlers_t.c`）

| op | 反编译要点 | 判读 |
|---|---|---|
| **0x9410** | `FUN_1034a4e0`：`FUN_102a0592(handle)` 取对象 → 检查 `*(int*)(psVar3+2)!=0` → 拷贝 0x70 字节 → 构造 **0x27=39 字节** 的块（`uStack_dc=1` + 各字段经 `func_0x1034af14` 变换）→ 用 `FUN_1021c974(...,0x27,...)` 回数据 | **读**：按句柄取状态块（39 字节），与探测的长度一致 |
| **0x9520** | `FUN_1030e3b4`：把参数填入结构 → `FUN_102fefce(0x10000000)` → `FUN_102fee5a(DAT_1030e708,…)` → `FUN_102feffa(0x10000000,&uStack_1c,5000)` → 回包 | **跨核实发消息**（0x10000000 目标）+ 等待 5000；Z7 II 文档：0x11 启用/0x22 关闭“服务标志” |
| **0x9521** | `FUN_1030e4da`：同上的跨核发送；另有 `FUN_1021c852(param_2, …,0xffffffff)` 把数据写回 | **读**：查服务数据块（Z7 II 语义） |
| **0x940E** | `FUN_1034ae48`：读 `(param_2+0x14)` 字节 + `(param_2+0x10)` int；按其选择 `_DAT_1034af10`/`_DAT_1034af0c` 写入 `*_DAT_1034af00`；再调 `func_0x1034acbe`/`func_0x1034abde(cVar1)`；返回 0x2007/0x2001 | **双参数命令**（与探测时间一致：无参/带参都超时/参数错） |
| **0x940F** | `FUN_1034a430`：`func_0x1034ae8e(&val)` → `func_0x102a3cb0((short)val, 0)`；返回 0x2002/0x2001 | 带 1 个 short 的**命令** |
| **0x940D** | `thunk_FUN_1034a0fc`：读 `*(param_2+0x10)`；`FUN_1021c7c0`/`FUN_1029f87c(...,0x20)`/`func_0x1034ae8e(&sStack_84)`；阈值 0xC / 0x3E；循环 0x15 项查表 | **查询+查表**（非简单 get） |

## 二十三、6 个 handler 的子函数反编译（2026-12-17 Round 7）

请求 17 个子函数，Ghidra 成功建了 8 个（`mods/v6_subs.c`，22.5 KB）：

| 函数 | 行为 |
|---|---|
| `0x1034AE8E` | 从 `_DAT_1034AF00` 读两个 short 到输出 |
| `0x1034AE76` | 值映射：0xFF/1→0；0→0x80；否则 v−0x80 |
| `0x1034AF14` | 两个 int 是否为零 → 位标志（0x80 / 0x01） |
| `0x1034ACBE` | 0x940E 的子函数（≈2.4KB）：维护一个结构，`func_0x102a1290`、`FUN_102a0884`、`FUN_10272790`、`func_0x10349f6e` 等；多处 `0x2CF` 魔数判断 |
| `0x1034ABDE` | 0x940E 的另一个子函数（1.5KB） |
| `0x102A3CB0` | 0x940F 调用（13 KB，大函数，无字符串） |
| `0x1034A01A` | 0x940D 的 0x2CF 分支调用 |
| `0x1034AE9A` | 0x940D 的 0x2CF 分支调用 |

### 观察

- 全部子函数**无字符串常量**（纯逻辑）
- 多次出现 `0x2CF`（719）——像某种记录类型/标识
- `0x1034AE76` 的映射（0xFF/1→0、0→0x80、其余 v−0x80）很像把内部值编码成 PTP 响应字节
- `0x1034AF14` 把“非零 = 0x80 / 0x01”组合成位域 → 典型的能力/标志序列化

## 二十四、与 Z7 II 的表结构对照（2026-12-17 Round 8）

| 项 | D7500 | Z7 II（C1.70 文档） |
|---|---|---|
| 记录大小 | **28 字节** | 28 字节 |
| 表 4 内容 | 0x9509–0x950F + 0x9407–0x940A（**11 项**） | 同（**11 项**） |
| 表 5 | 3 项：0x9520、0x9521、0x9522 | 12 项（0x9520、0x9521、0x9522、0x9523、0x9527…） |
| 表 1 | 43 项（0x90C0…） | 70 项 |

→ 结构一致，D7500 是更小/更老的子集；表 4 完全一致（11 项），进一步说明我们的读法正确。

### 命名依据

- Z7 II 文档只对 0x9520/0x9521 给了语义（服务标志 / 服务数据块）
- 0x940D–0x9410 在 Z7 II 中不存在（公告与 161 条分派里都没有）→ D7500 独有/更老一代的 op
- 这 4 个 op 目前只有**行为描述**（handler 反编译），没有官方/公开名字

## 二十五、0x940D 与 0x9410 共用一张 21 项 ID 表（2026-12-17 Round 9）

`0x940D` handler 引用的 `_DAT_1034a2dc = 0x115936F0`（镜像内）数据：

```
01 02 03 04 05 06 07 08  65 66 67 68  C9 CA CB CC CD CE CF D0 D1
```

——**正好是 0x9410 的 21 个合法参数**（探测得到：1–8、0x65–0x68、0xC9–0xD1）。

后面还有：
- `+0x16`：`u16 1..20`（20 项数值表）
- `+0x40`：`00 01 00 00 00 00 02 02 02 02 03…`（每项一个类别字节，0/1/2/3）

→ 0x940D 与 0x9410 操作**同一套 21 项 ID**：
- 0x9410 = 按 ID 读 39 字节状态块（已确认）
- 0x940D = 遍历这 21 项做查询/比较（代码里 `uVar9 < 0x15`、查 `+0x40` 的类别字节 0/1）

### 推测（未证实）

这 21 项是某一类相机设置（如“自定义设定/拍摄菜单项”），0x940D 可能是它们的**批量查询/枚举**，
0x9410 是**单项读取**。名字仍未知。

## 二十六、0x940E 选择“值映射函数”（2026-12-17 Round 10）

`0x940E` handler（FUN_1034ae48）里：

```c
cVar1 = *(char *)(param_2 + 0x14);
iVar2 = *(int *)(param_2 + 0x10);
if (cVar1 == 1) uVar3 = _DAT_1034AF10; else uVar3 = _DAT_1034AF0C;
*_DAT_1034AF00 = uVar3;      // 存一个函数指针
FUN_102ED1DE();
if (iVar2 == 1) iVar2 = func_0x1034ACBE(); else iVar2 = func_0x1034ABDE(cVar1);
FUN_102ED254();
```

而 `_DAT_1034AF0C = 0x1034A6AF`（Thumb），`_DAT_1034AF10 = 0x1034A6A1`（Thumb），反编译后是两个**极小的值映射函数**：

| 函数 | 行为 |
|---|---|
| `0x1034A6A0` | `v==0x80 → 0`；否则 `(v + 0x80) & 0xFF` |
| `0x1034A6AE` | `v==0x80 → 0`；否则 `(v*4 + 0x80) & 0xFF` |

→ **0x940E 的作用**：按参数（char 的值是否为 1）在两种“值编码/移位”方式之间切换，并把这个函数指针存进全局
`_DAT_1034AF00`；随后调用 `func_1034ACBE` / `func_1034ABDE` 做后续处理。

`0x940F` handler 先用 `FUN_1034AE8E`（从 `_DAT_1034AF00` 读两个 short）再调用 `FUN_102A3CB0((short)val, 0)` ——
即 **0x940F 用 0x940E 选定的映射/状态去执行查询**。二者是配套的。

## 二十七、Nikon 官网抓取（2026-12-17）

### D7500 官方固件

- `https://downloadcenter.nikonimglib.com/en/download/fw/528.html`：**最新 C 1.12**（D7500_0112.bin，24.85 MB），无更新版本
- 通过 `crossgate.nikonimglib.com` 重定向下载得到官方文件：
  - 大小 26,055,123 字节
  - SHA-256 `47E795E1164D4FCD45D53DB48D618979053B57D757EC5D213E1BB211809BA0EE`
  - **与本地 D7500_0112.bin 完全一致**（本地文件确为官方原版）
- SDK 站 `sdk.nikonimaging.com`：直接抓与浏览器访问都 **403**

### 同代机型 D500（C 1.40）对照

- 从 Nikon 官网下载 D500_0140.bin（26,645,063 字节；SHA-256 3D00B66B…24D84E）
- 用 D7500 的 XOR key 解密成功 → 4 个模块：`a1110_011601.bin`、`_wma_ver01.11.00`、`_tpcy_0009.bin`、`b1110_140.bin`
- D500 的 OperationsSupported 数组（0x177abfa 起）**同样包含**
  `0x940D、0x940E、0x940F、0x9410、0x9520、0x9521、0x9522`
  → 这 6 个 op 是 **Expeed 5 一代（D500/D7500）共有**的通用操作，不是 D7500 独有
- 仍无名称

### 可继续的“抓包”方向

1. 安装 Nikon 官方 PC 软件（如 Camera Control Pro / NX Studio / Webcam Utility）并用 USB 抓包（USBPcap/Wireshark）
   看它会用这些 opcode 的哪些参数（需临时切回 MTP 驱动）
2. 抓 SnapBridge（Android APK 反编译）对相机的 Wi-Fi PTP-IP 操作

## 二十八、Nikon 官方 D7500 SDK：4 个 opcode 正式命名（2026-12-17，换节点后）

通过 SDK 申请流程（selectcategory → selectsdk(D7500=0460) → rule → download）下载到
**S-SDKD7500-008BF-ALLIN.zip**（22.45 MB）。解压于 `camera/sdk_d7500/`。

### 官方 Command SDK 文档（410 页）

`Command/English/D7500UsbMtpE_01.pdf` → 提取文本 `camera/D7500UsbMtpE_01.txt`（556 KB）。

**官方操作码表（p.35）给出正式名称：**

| opcode | 官方名 | 参数 | 数据方向 |
|---|---|---|---|
| **0x940D** | **GetPicCtrlDataEx** | P1 PicCtrlItem、P2 DefaultFlag(0当前/1默认)、P3 ShootingMode(0拍照/1影片) | 相机→主机 PicCtrlData |
| **0x940E** | **SetPicCtrlDataEx** | P1 PicCtrlItem、P2 ModifiedFlag、P3 FormatType、P4 ShootingMode(缺省=拍照) | 主机→相机 PicCtrlData |
| **0x940F** | **DeleteMovieCustomPicCtrl** | P1 CustomPicCtrlItem（同 MovieActivePicCtrlItem） | 无 |
| **0x9410** | **GetMoviePicCtrlCapability** | P1 PicCtrlItem（同 MovieActivePicCtrlItem） | 相机→主机 PictureControlCapabilityData |

### 与实测的对应

- 0x9410 合法参数 =1–8、0x65–0x68(101–104)、0xC9–0xD1(201–209)
  vs 官方 `MovieActivePicCtrlItem`：1 Standard、2 Neutral、3 Vivid、4 Monochrome、
  5 Portrait、6 Landscape、7 Flat、8 Auto、**201–209 自定义画面控制 1–9**（100=Same as photography）
- **0x940D 验证**：`[1,0,1]` / `[1,1,1]` → OK（ShootingMode=1 影片受支持）；
  `[1,0,0]` → ParameterNotSupported（拍照模式不支持 Ex 版）
  - `[1,0,1]` 返回 32 字节：`01 00 00 53 54 41 4e 44 41 52 44…` = **“STANDARD”**
  - `[2,0,1]` → “NEUTRAL”；`[8,0,1]` → “AUTO”
  - 数据存于 `d7500/ptp_940d/`
- 官方错误码说明：`Parameter_Not_Supported` = 所需参数没给全（与我们此前“无参数/参数少 → PNS”一致）
- 0x940E 是 **Set**（主机→相机）、0x940F 是 **Delete** → 均未探测（写入类）

### 仍未命名的 2 个

- **0x9520、0x9521**：只出现在 SDK 的“支持操作列表”（p.385），**文档无单独章节** → 仍只有 Z7 II 文档语义

## 二十九、0x9520/0x9521 续查（2026-12-17，goal-7822b81f Round 1）

- 抓了 z72-qemu 仓库 `research/z7ii` 的 111 篇文档（107 篇成功），只有 ptp_operations 表格那一句提到 9520/9521，无更多解释
- 官方 D7500 SDK（410 页 Command spec + MAID3 文档）**没有** 9520/9521 的规格章节；二进制里也没有可对应常量
- 反编译两台共用的跨核发送函数（`mods/v6_svc.c`）：
  - `0x102FEFCE`：间接调用 `piVar1[2]`（函数指针表）
  - `0x102FEE5A`：遍历 10 个回调，命中即调
  - `0x102FEFFA`：`thunk_EXT_FUN_40033390(..., 0x10000000, ..., 5000)`（外部 ROM 区 0x400333xx 的调用）
  - → 0x9520/0x9521 是把消息发到 **外部固件/ROM（0x4xxxxxxx 区）的某服务**，不是本地简单逻辑
- 固件字符串里没有 MTP/ServiceFlag/ServiceData 相关名字（只有 DeviceServices 描述串）

### 仍未解

- “服务”指什么：0x9520/0x9521 的目标是 0x10000000 的跨核/外部服务；名字未知
- D7500 上 0x9521 的合法参数：Z7 II 说 P1=0，D7500 实测 PNS（启用服务后亦然）

## 三十、0x9521 参数形态与 prep 回调（2026-12-17，goal-7822b81f Round 1 续）

### 动态（启用 0x9520(0x11) 之后扫）

| 形态 | 结果（0..0x7F） |
|---|---|
| `[0,x]` | 128× ParameterNotSupported |
| `[0,0,x]` | 128× ParameterNotSupported |
| `[0,x,0]` | 128× ParameterNotSupported |
| `[x,0]` | x=0 → ParameterNotSupported；x>0 → InvalidParameter |
| `[0,0,0,0,0]` 等 5 参数 | ParameterNotSupported（首参非0 → InvalidParameter） |
| 然后 0x9520(0x22) 关闭 | OK |

### 静态

- **prep 回调 0x1030E387**：`FUN_1030e386` 只 `return 1`（无校验）
- **traversal 0x1030E385**：`FUN_1030e384` 空函数
- → 参数校验不在 prep；在更外层（分派/包检查）
- 记录 `+0x04 attr` 的可观察规律：**1 = 数据阶段由相机发出（in），0 = 无数据（或 out）**
  例：0x90CA/0x940D/0x9410/0x941C/0x9521/0x9522 = 1；0x940C/0x940E/0x940F/0x9420/0x9520 = 0（与官方数据方向一致）

### 结论（暂）

- D7500 的 0x9521 在任何已试的参数形态下都不接受（PNS）→ 很可能需要**运行状态**（“服务”登记/数据块存在），而不是参数写法问题
- 与 Z7II“按运行状态选择两个构造函数”的描述一致：没数据时可能就回 PNS

## 三十一、“服务”的线索（2026-12-17，goal-7822b81f Round 2）

### 0x9520/0x9521 handler 用到的全局（都是 RAM 地址，静态无内容）

| 全局 | 值 | 性质 |
|---|---|---|
| `DAT_1030E708` | 0x20000280 | RAM |
| `DAT_1030E70C` | 0x406B14DC | RAM（结构缓冲） |
| `DAT_1030E710` | 0x1030E38B | 代码（Thumb） |

### “服务”可能指什么（推测）

- Z7II 把 0x9520/0x9521 放在表 5，与 0x9522（预览）、0x9523（定位）、9527–9529（上传文件）、
  952B（**Wireless Transmitter Utility 的四位认证码**）同组 → 这一组是 **网络/无线传输服务**相关
- D7500 固件里有 `WT-4 / WT-5 / WT-7`、`SnapBridge`、`eSyscCommandId_WirelessDevice*` 等字符串
  → D7500 也有无线/网络服务子系统
- 推测：0x9520 的“服务标志”很可能是**无线/网络服务（WT/SnapBridge 侧）的启用/关闭**，
  0x9521 是查询该“服务数据块”

（置信度：中。没有直接证据把“服务”绑定到具体哪个子系统。）

## 三十二、“服务”在 Z7 II 文档中的两个候选（2026-12-17，goal-7822b81f Round 3）

Z7 II 文档里“服务标志”出现于：

1. **固件更新服务**（`firmware_update.md` / `ptp_service.md`）：
   - F001 进入服务、F002 退出服务，各带“服务标志”（`0xB188BC80` 等）
   - “不能把进入、退出服务视为一次普通的 RAM 标志写入”
2. **PTP 内层服务表**（0x94FD–0x94FF 的 175 项服务表）

→ “服务”很可能指 **固件更新/内层服务**（而不是先前猜的无线服务）；但 0x9520/0x9521 的
行描述没写明是哪一个，**无法定论**。

### 另外

- 0x9521 在 D7500 上对 P1=0 回 ParameterNotSupported，与官方含义“缺参数”相符
  （SDK 里 PNS 的含义是“某个参数没给”），但给再多参数（最多 5 个）仍 PNS → 
  可能需要的参数值不是 0（与 Z7 II 的“P1 必须为 0”冲突），或依赖运行状态。
- D7500 的 sel5 只有 0x9520/0x9521/0x9522（含 preview），没有 Z7 II 的 9527–952B 一整套上传/固件功能 → 
  两代“服务”可能不是同一套。

### 结论

- 0x9520：语义确定（中高）——启用/关闭“服务标志”
- 0x9521：语义来自 Z7 II 文档（中）——查询“服务数据块”；D7500 行为未复现
- “服务”确切所指：**未定**（候选：固件更新服务 / 内层服务；也可能与无线相关）

## 三十三、盲扫继续（2026-12-17，goal-5483508b Round 1）

### 0x9520 的参数结构

扫描 0x101–0x10000：**510 个 OK**，全部是低字节 0x11 或 0x22 的值：

```
0x011 0x022 0x111 0x122 0x211 0x222 ... 0xFF11 0xFF22
```

→ 高 8 位任意、只看低字节（与 handler 读 `*(char*)(param_2+0x14)` 一致）
→ 确认 Z7 II “低字节 0x11 启用 / 0x22 关闭”

“高字节 = 服务 ID”假设：对 h=0..0xFF，启用 `(h<<8)|0x11` 后查 `0x9521 [h]`
→ h=0: PNS；h=1..255: InvalidParameter → 不成立

### 0x9521 新扫

- `[0,0,x]` x=0..0x10000：**65537 个全 ParameterNotSupported**

累计无 OK 的形态：`[x]` 0..0x10000、`[x,0]` 0..0x100、`[0,x]` 0..0x10000、`[0,0,x]` 0..0x10000、
`[0,x,0]`、`[0,0,0,0,0]`、服务 ID 假设。

### 判断

0x9521 的失败是**运行状态**（服务数据块不存在）而非参数取值。

## 三十四、驱动切回 MTP + 官方 SDK 示例可运行（2026-12-17，goal-5483508b Round 3）

### 操作（人工+自动化）

- 用提权守护（elev_daemon）+ 设备管理器 GUI 自动化：
  - 设备管理器 → 通用串行总线设备 → NIKON DSC D7500 → 更新驱动程序 → 浏览我的电脑 →
    让我从计算机上的可用驱动程序列表中选取 → **MTP USB 设备** → 下一步
  - 第一次点错（选中“NIKON DSC D7500”= 当前 WinUSB 驱动），无变化；
    第二次点准（蓝色高亮 MTP USB 设备）后成功：`DEVPKEY_Device_Service = WUDFWpdMtp`，
    `Class = WPD`，`FriendlyName = D7500`
  - 注：`pnputil /add-driver wpdmtp.inf /install` 单独做并不会自动改绑定

### 结果

- MTP 恢复：`shell_probe.ps1` 能看到 D7500 → 可移动存储（DCIM）
- **官方 SDK 示例 `Type0021Ctrl.exe` 可运行**（菜单：1 Select Device / 2 AsyncRate /
  3 IsAlive / 4 Name / 5 ModuleType / 6 Version / 0 Exit），但只跑到了主菜单（stdin 空就退出）
- `NkdPTP.dll` 走 WPD（`IPortableDevice`），所以之前 WinUSB 下跑不了

### 下一步

1. 驱动相机进入 sub menu（Select Device → 各设置菜单）看有没有“服务/服务数据块”
2. 或用 WPD/DeviceServices 寻找“服务”对象
3. 再切回 WinUSB 测 0x9521

## 三十五、官方 SDK 示例连机成功（2026-12-17，goal-5483508b Round 4）

通过管道驱动 `Type0021Ctrl.exe`：

- `1`（Select Device）→ 列出 `1. ID = 1` → `1` 选中 → 报 “Source object is opened.” →
  进入子菜单 1（菜单里有：Select Item Object / Camera settings(1)(2) / Shooting Menu /
  Live View / Custom Menu / Async / Autofocus / Capture / TerminateCapture / PreCapture /
  CaptureAsync / AFCaptureAsync / DeviceReady / MirrorUpCancel / SaveCameraSetting）
- 再选 `2`（Camera settings(1)）→ 列出 22 项（IsAlive / Name / Interface / DataTypes /
  BatteryLevel / FlashMode / LockFocus / LockExposure / ExposureStatus / ExposureMode /
  ShutterSpeed / Aperture / FlexibleProgram / ExposureComp / MeteringMode / FocusMode /
  AFMode / FocusAreaMode / FocusPreferredArea / FocalLength / ClockDateTime / SaveMedia）
- 没有任何“服务 / 服务数据块”相关的菜单项

→ 官方 SDK 的交互没有提供“服务”的概念；它的能力项都是普通的拍摄控制/设置。

### 相机状态

- 目前相机在 **MTP** 驱动（WUDFWpdMtp），Windows 里能看到 D7500/可移动存储

## 三十六、DeviceServices 操作码排查（2026-12-17，goal-5483508b Round 5）

- D7500 的 OperationsSupported 数组（0x16FE9C0）共 60 项，末项 `0x9522`，**没有** Microsoft
  MTP DeviceServices 的 `0x9301–0x930A`
- 全文搜 `0x9301,0x9302,0x9303,0x9304` 序列：命中 0x1AE9FE，但这是 **Thumb 指令编码**
  （`str r3,[sp,#4]` 等把常量压栈），非操作码表
- → `Microsoft.com/DeviceServices: 1.0` 只是 MTP 描述串，D7500 未实现那套 DeviceServices 操作

## 三十七、本轮结论（goal-5483508b）

1. 盲扫已穷尽：0x9521 在所有已试参数形态下都 PNS/InvalidParameter，无 OK
2. 官方 SDK（走 MTP/WPD）能连机（Type0021Ctrl.exe 可 Select Device、读设置、Capture 等），
   但 SDK 里**没有“服务”概念**
3. D7500 也没有 Microsoft DeviceServices 的 0x93xx 操作
4. 静态：0x9520/0x9521 的 10 回调表在 RAM（0x405C7EEC），目标为外部 ROM 0x400333xx —
   静态看不到实体名

→ 0x9521 与“服务”的确切含义仍无法从现有手段（静态/公开资料/只读 PTP/MTP SDK）确定。
