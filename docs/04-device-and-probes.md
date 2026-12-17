# 04 · 真机 USB/PTP 探测（只读）

> 环境：D7500 USB 直连；Zadig 2.9 把相机从 Windows MTP 驱动（WUDFWpdMtp）切到 **WinUSB**；
> 用 ptpy（libusb）建立 PTP 会话。**全程只做 Get 类操作。**

## 1. 连接

| 项 | 值 |
|---|---|
| USB ID | `04b0:0440`（Nikon D7500） |
| Interface | class 6 / subclass 1 / protocol 1 |
| 端点 | Bulk IN 0x81、Bulk OUT 0x02、Interrupt IN 0x83 |
| 驱动 | WinUSB（切换前 WUDFWpdMtp / 设备类 WPD） |
| 库 | ptpy + pyusb + libusb-package |

## 2. DeviceInfo（真机回传）

| 字段 | 值 |
|---|---|
| Model | **D7500** |
| SerialNumber | `<redacted>` |
| DeviceVersion | **V1.10**（PTP 实现版本，不是固件版本；固件是 C1.12） |
| VendorExtensionID | **Microsoft**（`Microsoft.com/DeviceServices: 1.0`） |
| VendorExtensionVersion | 100 |

## 3. 支持的 61 个操作（DeviceInfo 统计）

- 标准 PTP（45 个，名字）：GetDeviceInfo、OpenSession、CloseSession、GetStorageIDs、
  GetStorageInfo、GetNumObjects、GetObjectHandles、GetObjectInfo、GetObject、GetThumb、
  DeleteObject、SendObjectInfo、SendObject、InitiateCapture、FormatStore、GetDevicePropDesc、
  GetDevicePropValue、SetDevicePropValue、GetPartialObject、Capture、AFDrive、SetControlMode、
  DelImageSDRAM、GetLargeThumb、CheckEvents、DeviceReady、SetPreWBData、GetVendorPropCodes、
  AFCaptureSDRAM、GetPictCtrlData、SetPictCtrlData、DelCstPicCtrl、GetPicCtrlCapability、
  StartLiveView、EndLiveView、GetLiveViewImg、MfDrive、ChangeAFArea、AFDriveCancel、
  InitiateCaptureRecInMedia、GetVendorStorageIDs、StartMovieRecInCard、EndMovieRec、
  TerminateCapture、GetPartialObjectHiSpeed
- **数字型 vendor opcode（15 个）**：

```
0x9402 0x9403 0x9404 0x9405 0x9406
0x940C 0x940D 0x940E 0x940F 0x9410
0x941C 0x941D 0x9420
0x9520 0x9521
```

> 说明：DeviceInfo 报 61 个操作；固件数组 `0x16FE9C0` 解析出 60 项（末项 `0x9522`）。
> 另有 0x9522、0x941C 等由别处代码给出；两边计数差 1 的差异未查清（不影响结论）。

## 4. 支持的 22 个属性（全部读取成功）

标准属性：BatteryLevel(100)、ImageSize(5568x3712)、CompressionSetting(13)、WhiteBalance(2)、
FNumber(500)、FocalLength(2000)、FocusMode(32786)、ExposureMeteringMode(3)、FlashMode(2)、
ExposureTime(31)、ExposureProgramMode(1)、ExposureIndex(100)、ExposureBiasCompensation(333)、
DateTime(20261217T145813)、StillCaptureMode(2)、BurstNumber(1)、FocusMeteringMode(32784)、
Artist、CopyrightInfo

厂商属性（MTP 层）：`0xD303`(UInt8=1)、`0xD406`(字符串
`Windows/6.0.5330.0 MTPClassDriver/6.0.5330.0`，由主机提供)、`0xD407`(UInt32=1)

每个属性都拿到了描述符（DataTypeCode / GetSet / 默认值 / 枚举或范围）。

**电量**：`BatteryLevel = 100`（首次读出）；后续由 `tools/overnight_scan.py` 每 3 分钟
读一次写 `data/scan_overnight/battery.log`（如果连得上）。

## 5. GetVendorPropCodes (0x90CA)

- 参数 0 → OK，**436 字节**
- 结构：`u32 count = 216` + 216 × `u16` 厂商属性码（`0xD015 … 0xD314`）
- 已保存 `data/ptp_vendor_prop_codes.csv`；对照 libgphoto2 2.5.34 的
  `PTP_DPC_NIKON_*`：**57/216 有公开名称**（如 0xD015 ResetBank0、0xD016 RawCompression、
  0xD017–0xD01E 白平衡偏置、0xD01F 白平衡预设号…）
- 带名称版：`data/ptp_vendor_prop_codes_named.csv`
- 0xD303 / 0xD406 / 0xD407 不在这 216 里（MTP 层属性）

## 6. GetEventEx (0x941C)

- 参数 0 → OK，`Data = 00 00 00 00`（4 字节，事件计数 0）
- 证实 0x941C 为只读查询

## 7. 探测工具

| 文件 | 用途 |
|---|---|
| `tools/probe_941c.py` | 0x941C GetEventEx 只读探测 |
| `tools/probe_90ca.py` | 0x90CA GetVendorPropCodes |
| `tools/probe_param.py` | 单次带参数探测（打印 ResponseCode/Data） |
| `tools/probe_940d_data.py` | 0x940D GetPicCtrlDataEx 数据读取 |
| `tools/ptp_scan.py` | 单会话批量扫描（3.3 秒/1000 值，带健康检查） |
| `tools/overnight_scan.py` | 整夜盲扫（可续跑、自动重连、电量日志、~1000-1050 次/秒） |
| `tools/blind_*.py` / `serviceid_*.py` / `scan_9521_shapes.py` | 0x9521/0x9520 参数盲扫 |

## 8. 注意（踩过的坑）

- ptpy 对**已知** opcode 必须传**名字字符串**（不是 int），否则
  `Dataphase operation code missmatch`
- Python 3.11：`ptpy` 需要 `collections.Sequence` 等 shim
- 用 `device=dev` 传 pyusb 设备；libusb DLL 要 `os.add_dll_directory`
- 0x940E 无参数/`[0]` 会 USB timeout，需重新连接（`tools/ptp_scan.py` 只做只读探测，
  没有触发这个）
- 0x9410 数据在 `data/ptp_9410/`；0x940D 数据在 `data/ptp_940d/`
