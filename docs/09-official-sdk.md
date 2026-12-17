# 09 · 官方 D7500 SDK 的获取与发现

> 注意：Nikon SDK 文档标注 “Confidential — Do Not Copy”。**本仓库只记录结论/事实，
> 不含 SDK 的任何原文、PDF、二进制或头文件。**

## 1. 获取过程

1. 打开 `https://sdk.nikonimaging.com`
2. 走 `apply` 流程：
   - `/apply/guide` → Next
   - `/apply/selectcategory`：勾选 **“Remote control functions for Digital-SLR cameras and
     Mirrorless cameras”**（checkbox value=01）
   - `/apply/selectsdk`：勾选 **D7500**（checkbox value=**0460**）
   - `/apply/rule`：勾选同意许可协议（checkbox value=01）
   - `/apply/download`：得到下载链接 `/apply/downloaddsd?sdkCode=0460`
3. 浏览器下载得到 **`S-SDKD7500-008BF-ALLIN.zip`**（22,453,471 字节，22.45 MB）

> 之前 `sdk.nikonimaging.com` 一直返回 403；换 VPN 节点后可访问（应是 CDN/节点问题）。

## 2. 包内容

```
S-SDKD7500-008BF-ALLIN/
  Command/English/D7500UsbMtpE_01.pdf   （410 页；Command API 规格）
  Command/Japanese/D7500UsbMtpJ_01.pdf
  Module/ReadMe_Eng.txt
  Module/Documents/English/MAID3(E).pdf, MAID3Type0021(E).pdf,
                           Type0021 Sample Guide(E).pdf, Usage of Type0021 Module(E).pdf
  Module/Win/  Binary Files/x64 (NkdPTP.dll, NkRoyalmile.dll, dnssd.dll)
               Header Files (Maid3.h, Maid3d1.h, ...)
               Sample Program (Type0021_CtrlSample_Win, VS2017 工程 + 预编译 exe)
  Module/Mac/...（dylib / framework / 头 / 样例）
```

## 3. 从 Command SDK 文档得到的结论

- 操作码表（p.35）：
  - 0x940D **GetPicCtrlDataEx**（6.2.2.14）
  - 0x940E **SetPicCtrlDataEx**（6.2.2.15）
  - 0x940F **DeleteMovieCustomPicCtrl**（6.2.2.17）
  - 0x9410 **GetMoviePicCtrlCapability**（6.2.2.19）
- 参数/数据方向/错误码见 [docs/03-opcode-results.md](03-opcode-results.md)
- 官方枚举 `MovieActivePicCtrlItem`（0xD237）：
  1 Standard / 2 Neutral / 3 Vivid / 4 Monochrome / 5 Portrait / 6 Landscape / 7 Flat / 8 Auto /
  100 Same as photography setting / 201–209 Custom picture control (1–9)
- **0x9520 / 0x9521 没有规格小节**；只在 p.385 的 OperationsSupported 列表中出现
- `Parameter_Not_Supported` 的官方解释 = 所需参数没有给全
- D7500 的 OperationsSupported（数组）也访问不到 0x9301–0x930A（Microsoft DeviceServices）

## 4. MAID3 / Type0021 模块

- `NkdPTP.dll` 走 WPD（`IPortableDevice`、`IWRMPortableDeviceEventCallback`）→ 需要 MTP 驱动，
  WinUSB 下跑不了
- 切回 MTP 后，用管道驱动 `Type0021Ctrl.exe`：
  - 主菜单：1 Select Device / 2 AsyncRate / 3 IsAlive / 4 Name / 5 ModuleType / 6 Version / 0 Exit
  - `1` → 列 `1. ID = 1` → `1` → **“Source object is opened.”** → 子菜单 1：
    Select Item Object / Camera settings(1)(2) / Shooting Menu / Live View / Custom Menu /
    Async / Autofocus / Capture / TerminateCapture / PreCapture / CaptureAsync /
    AFCaptureAsync / DeviceReady / MirrorUpCancel / SaveCameraSetting
  - Camera settings(1) 列 22 项：IsAlive / Name / Interface / DataTypes / BatteryLevel /
    FlashMode / LockFocus / LockExposure / ExposureStatus / ExposureMode / ShutterSpeed /
    Aperture / FlexibleProgram / ExposureComp / MeteringMode / FocusMode / AFMode /
    FocusAreaMode / FocusPreferredArea / FocalLength / ClockDateTime / SaveMedia
- **SDK 里没有“服务”这个概念**：`Maid3*.h` 搜 `Service` 0 命中；菜单也没有

## 5. 官方 SDK 二进制检查

- `NkdPTP.dll` / `NkRoyalmile.dll` 里找不到 0x9520/0x9521 常量（u16/u32）
- `Type0021Ctrl.exe` 有一处 `0x9520` 但位于数据区（不是引用）
- 这符合“这两个 op 不是给 PC SDK 用的”

## 6. 使用边界

- 该 SDK 许可协议对再分发有约束；本仓库只引用事实结论
- 文档的 “Confidential — Do Not Copy” 已遵守：仓库中没有任何 SDK 原文
