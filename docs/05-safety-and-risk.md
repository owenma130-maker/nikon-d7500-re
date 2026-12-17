# 05 · 安全边界与风险分级

## 硬性规则（Gate 4）

- **不写固件、不刷机、不写相机。** 只做只读 Get 类 PTP 操作。
- 不向相机发送 libgphoto2 标为 Write/动作 的 opcode。
- 所有探测失败都能通过重连/重开相机恢复；探测前先评估"是否可重启恢复"。

## opcode 风险分级

### 只读（可安全探测）

| opcode | 名称 | 备注 |
|---|---|---|
| 0x941C | GetEventEx | 已实测：OK，4 字节事件计数 |
| 0x90CA | GetVendorPropCodes | 已实测：OK，436 字节 |
| 0x940D | GetPicCtrlDataEx | 已实测（`[1,0,1]` 等） |
| 0x9410 | GetMoviePicCtrlCapability | 已实测（21 个合法参数） |
| 0x9520 | 服务标志（Z7 II） | 实测 OK（0x11 启用 / 0x22 关闭），只切标志 |
| 0x9521 | 服务数据块查询 | 只读；但 D7500 上 PNS |
| 0x9522 | （Z7 II：预览读取） | 未探测 |
| 0x9509–0x950F、0x9407–0x940A | Z7 II 同类表 | 未探测 |

### 写 / 动作类（**禁止发送**）

| opcode | libgphoto2 名称 | 风险 |
|---|---|---|
| 0x9402 | PTP_OC_NIKON_StartSpotWb | 白平衡动作 |
| 0x9403 | EndSpotWb | 动作 |
| 0x9404 | ChangeSpotWbArea | 动作 |
| 0x9405 | MeasureSpotWb | 动作 |
| 0x9406 | EndSpotWbResultDisp | 动作 |
| 0x940C | CancelImagesInSDRAM | 取消 SDRAM 里的照片（副作用） |
| 0x941D | MirrorUpCancel | 反光板动作 |
| 0x9420 | SaveCameraSetting | 存设置 |
| **0x940E** | **SetPicCtrlDataEx** | **写画面控制**（官方 Set） |
| **0x940F** | **DeleteMovieCustomPicCtrl** | **删除影片自定义画面控制**（官方 Delete） |

## 已知的副作用与恢复经验

- 0x940E 在无参数/`[0]` 时会让 USB 超时 → 之后 `USBError(32, 'Pipe error')`；
  恢复方法：重新建立连接（`recover_link.py`），脚本里已做自动重连。
- 切驱动：Zadig 切 WinUSB；恢复 MTP 用设备管理器 → D7500 → 更新驱动程序 →
  从列表选 **“MTP USB 设备”**（`pnputil /add-driver wpdmtp.inf /install` 不会自动改绑定）。
- 相机空闲可能自动关机 → 扫描脚本掉线。建议把 Auto power off 调长/关闭。

## 本次研究实际发生过的“写”操作

严格说，除只读 Get 之外的只有：

1. **0x9520**（0x11 启用/0x22 关闭服务标志）——按用户"这种卡住能重启恢复的一律同意"批准
2. 驱动切换（Zadig ↔ 设备管理器）——不写相机

**没有**刷写固件、没有写相机设置/属性（SetDevicePropValue、SetPicCtrlData 都没发过）。

## 恢复 MTP 的步骤

1. Win+X → 设备管理器（或 `devmgmt.msc`）
2. 找到 **NIKON DSC D7500**（在“通用串行总线设备”或“便携设备”下）
3. 右键 → 更新驱动程序 → 浏览我的电脑 → 让我从计算机上的可用驱动程序列表中选取
4. 选 **MTP USB 设备** → 下一步
5. 检查：`Get-PnpDeviceProperty -InstanceId 'USB\VID_04B0&PID_0440\<redacted>' -KeyName DEVPKEY_Device_Service`
   → 应为 `WUDFWpdMtp`

## 当前（截至 2026-12-17 22:04）

- 驱动 = **WinUSB**（扫描用）
- 相机 = 不在 USB 上（20:57 掉线后未回；脚本在重试）
