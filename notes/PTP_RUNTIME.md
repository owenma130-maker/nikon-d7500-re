# PTP 运行时探测（真机，只读）—— 2026-12-17

环境：D7500 USB 直连；用 Zadig 将相机从 Windows MTP 驱动（WUDFWpdMtp）切到 **WinUSB**；
用 ptpy（libusb）建立 PTP 会话。**全程只做 Get 类操作，未写入相机。**

## 1. 连接

| 项 | 值 |
|---|---|
| USB | `04b0:0440`（Nikon D7500），interface class 6 / subclass 1 / protocol 1 |
| 端点 | Bulk IN 0x81、Bulk OUT 0x02、Interrupt IN 0x83 |
| 驱动 | WinUSB（切换前 WUDFWpdMtp） |
| 库 | ptpy + pyusb + libusb-package（Python 3.11 需补 `collections.Sequence` 等） |

## 2. DeviceInfo（真实回传）

| 字段 | 值 |
|---|---|
| Model | **D7500** |
| SerialNumber | `<redacted>` |
| DeviceVersion | **V1.10**（MTP/PTP 实现版本，不是相机固件号） |
| VendorExtensionID | **Microsoft**（`Microsoft.com/DeviceServices: 1.0`，即 MTP 模式） |
| VendorExtensionVersion | 100 |

## 3. 支持的 61 个操作

标准 PTP：`GetDeviceInfo, OpenSession, CloseSession, GetStorageIDs, GetStorageInfo, GetNumObjects, GetObjectHandles, GetObjectInfo, GetObject, GetThumb, DeleteObject, SendObjectInfo, SendObject, InitiateCapture, FormatStore, GetDevicePropDesc, GetDevicePropValue, SetDevicePropValue, GetPartialObject, Capture, AFDrive, SetControlMode, DelImageSDRAM, GetLargeThumb, CheckEvents, DeviceReady, SetPreWBData, GetVendorPropCodes, AFCaptureSDRAM, GetPictCtrlData, SetPictCtrlData, DelCstPicCtrl, GetPicCtrlCapability, StartLiveView, EndLiveView, GetLiveViewImg, MfDrive, ChangeAFArea, AFDriveCancel, InitiateCaptureRecInMedia, GetVendorStorageIDs, StartMovieRecInCard, EndMovieRec, TerminateCapture, GetPartialObjectHiSpeed`

**数字型 vendor opcode（15 个）**：

```
0x9402 0x9403 0x9404 0x9405 0x9406
0x940C 0x940D 0x940E 0x940F 0x9410
0x941C 0x941D 0x9420
0x9520 0x9521
```

## 4. 支持的 22 个属性（全部读取）

标准：BatteryLevel(100)、ImageSize(5568x3712)、CompressionSetting(13)、WhiteBalance(2)、FNumber(500)、FocalLength(2000)、FocusMode(32786)、ExposureMeteringMode(3)、FlashMode(2)、ExposureTime(31)、ExposureProgramMode(1)、ExposureIndex(100)、ExposureBiasCompensation(333)、DateTime(20261217T145813)、StillCaptureMode(2)、BurstNumber(1)、FocusMeteringMode(32784)、Artist、CopyrightInfo

厂商：`0xD303`(UInt8=1)、`0xD406`(字符串 `Windows/6.0.5330.0 MTPClassDriver/6.0.5330.0`，由主机提供)、`0xD407`(UInt32=1)

每个属性都拿到了描述符（DataTypeCode / GetSet / 默认值 / 枚举或范围）。

## 5. 静态对照（b1450）

- **OperationsSupported 数组**在固件里有多份（按模式）：
  - `0x116FE9C0` 起：`0x1003,0x1004,…,0x9201,0x9402,0x9403,…,0x9521,0x9522`
  - `0x116FEA40` 起：另一份（多 `0x9801..0x9805`）
  - `0x116FEAC0` 起：`0x4001…` / `0xC101…` / `0xC700` / `0x5003…`（另一模式）
- **vendor 分派表（12 字节一项 `{u32 op, u32 p1, u32 p2}`）**：
  - `0x10869104`：`0x9520,0x9521,0x9527,0x9528,0x9529` → 两两一对 handler
    例 `0x9520 → 0x10146C45 / 0x10146C73`；`0x9521 → 0x10146C7B / 0x10146CA3`
  - `0x1128B0C4`：`0x9509–0x950F` → `0x1024D6E7…`
- 反编译 `0x10146C7A`（0x9521 的 handler）：连续调用 `FUN_1015B796(dst, src, size)` 逐段拷贝
  （0x10 / 0xC / 8 / 0x2C8 / 0x2E4 / 0x304 / 0x324 / 0x328 / 0x330 / 0x340 / 0x348 …），
  像在**组装一个较大的响应结构**（能力/厂商属性表类），不是内存 dump。
- `0x9402–0x9420` 未找到 12 字节形状的分派项；用立即数扫描（movw/cmp）也没找到清晰的 switch
  （只见 0x276AA6 一带的“opcode 范围判定”小工具、0xD986E 的数值比较）→ **结论未定**

## 6. 边界

- USB/PTP 只能拿到设备与设置级信息；**没有固件版本号、没有内存读取、没有日志回传**。
  与 `DEBUG_ACCESS.md` 的静态结论一致（调试通道在 UART0 的 T-Monitor）。
- 相机仍连接在 WinUSB 驱动上；恢复 MTP：设备管理器 → NIKON DSC D7500 → 更新驱动 → MTP USB Device。

## 7. 补充只读探测（2026-12-17，后续轮次）

### 7.1 GetEventEx（0x941C）

| 操作 | 参数 | 返回 |
|---|---|---|
| 0x941C GetEventEx | 0 | `ResponseCode=OK`，`Data=00 00 00 00`（4 字节） |

### 7.2 GetVendorPropCodes（0x90CA）

| 操作 | 参数 | 返回 |
|---|---|---|
| 0x90CA GetVendorPropCodes | 0 | `ResponseCode=OK`，436 字节 |

结构：`u32 count = 216` + 216 × `u16` 厂商属性码（0xD015 … 0xD314）。

- 已保存：`ptp_vendor_prop_codes.csv`（全部 216 个）
- 已对照 libgphoto2 2.5.34 的 `PTP_DPC_NIKON_*`：**57/216 有公开名称**（如 0xD015 ResetBank0、0xD016 RawCompression、0xD017–0xD01E 白平衡偏置、0xD01F 白平衡预设号…）
- 带名称版：`ptp_vendor_prop_codes_named.csv`
- 0xD303 / 0xD406 / 0xD407 不在该 216 列表里（那是 MTP 层属性）

### 7.3 注意

- ptpy 已知名字的 opcode 必须用 **名字字符串** 传（否则 dataphase 比较会把 int 与解析出的名字比较，报 missmatch）
- 本次只做 Get 类：0x941C、0x90CA
