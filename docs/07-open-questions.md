# 07 · 未解问题与后续路线

## 1. 0x9521 在 D7500 上为何总是 PNS

- Z7 II 文档说 P1 必须为 0；D7500 上 `[0]`、`[0,x]`、`[0,0,x]`、`[0,x,0]`、5 参数
  全是 `ParameterNotSupported`；任何以非 0 开头的都变成 `InvalidParameter`
- handler 反编译显示它**不校验参数**（只拷贝到跨核消息），prep 回调也只 `return 1`
  → 参数校验在更外层的分派/包检查
- 结论：**像运行状态问题**（“服务数据块”不存在），而不是参数写法

## 2. “服务”到底指什么

候选：

1. **固件更新服务**（Z7 II `firmware_update.md` / `ptp_service.md` 里的 F001/F002 服务标志）
2. **PTP 内层服务表**（Z7 II 的 175 项服务表）
3. 无线/网络服务（WT-4/5/7、SnapBridge）——Z7 II 表 5 同组有 952B（WT 认证码），但
   D7500 的 sel5 只有 0x9520/9521/9522，没有 Z7 II 的 9527–952B

## 3. 两条硬路径（需要外部条件）

- 静态：0x9520/0x9521 用到的 10 回调表在 RAM（`0x405C7EEC`）；跨核目标在外部 ROM
  `0x400333xx` → 静态看不到实体名
- 运行时：UART0 T-Monitor 读 RAM（0x20000280 / 0x406B14DC / 0x405C7EEC）可看“服务数据”
- 或 Nikon 内部资料

## 4. 官方 SDK 侧的可能性

- D7500 **Command SDK**（410 页）不收录 0x9520/0x9521 的规格
- **MAID3 / Type0021 模块** 能连机（`Type0021Ctrl.exe` 实测：Select Device → “Source object is opened.”）
- SDK 无任何“服务”菜单/API（`Maid3*.h` 搜 `Service` 0 命中）
- 所以“让服务有数据”不能通过官方 SDK 达成

## 5. 后续可选动作

- 继续整夜扫描 `0x9521 [0,x]`（当前 19:23 起扫到 0x5213C8；20:57 掉线后等待相机重连）
- 或试其它参数形态（`[0,0,x]` 已扫到 0x10000 上限）
- 找一台 Z 系列实机验证 `0x9521`（Z7 II 上应能成功）；如果能对比两代 handler/表，
  可能定位差异
- 查 Nikon 固件更新服务的“服务标志”（`0xB188BC80` 等）与 0x9520 的对应关系（Z7 II 未定）

## 6. 相关文档/资料

- Z7 II：`ptp_operations.md`（表 5 的 9520/9521 行）、`ptp_dispatch.md`、`ptp_service.md`、
  `firmware_update.md`（服务标志语境）
- libgphoto2 2.5.34 `ptp.h`（10 个公开名称）
- 本仓库 `notes/PTP_VENDOR_SAFETY.md` §29–37（两轮续查的完整记录）
