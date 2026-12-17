# 08 · 时间线（2026-12-17）

（本仓库文档整理于当日 22:49；后续更新见 git log）

| 时间 | 事件 |
|---|---|
| 白天 | 固件容器格式确认：D7500_0112.bin 26,055,123 B；3 模块（a1450/_wma_ver01.11.00/b1450_112.bin）；XOR 解密（T1/T2/T3）、CRC-16/XMODEM、目录/校验链；本地重加密 round-trip 通过 |
| 白天 | 驱动从 MTP 切 WinUSB（Zadig 2.9）；ptpy 连机；DeviceInfo（D7500 / 61 ops / 22 props）；读 0x941C（4 字节 0）、0x90CA（436B/216 码，57 个 libgphoto2 名称） |
| 白天 | 6 个未知 op：无参数全部被识别、参数扫描；**0x9410** 首获 21 个合法参数 + 39 字节数据；0x940D/0x940F 参数扫描；0x9520 / 0x9521 行为初探 |
| 白天 | 静态：分类器（0x276AA6…）、分派链（0x154AD0 → 0x250C16 → 0x250C48）、**28 字节记录**、6 张选择器表（sel0–sel5）、6 个 op 的 handler 反编译 |
| 白天 | 对照 Z7 II（JKWTCN/z72-qemu）：28 字节表结构相同；sel4 一致；0x9520/0x9521 语义来自 Z7 II 文档 |
| 白天 | 换 VPN 节点后 sdk.nikonimaging.com 可访问 → 走申请流程（类别→D7500(0460)→协议→下载）→ 得到 **S-SDKD7500-008BF-ALLIN.zip**（22.45 MB） |
| 白天 | 官方 Command SDK（410 页 D7500UsbMtpE_01.pdf）：**0x940D GetPicCtrlDataEx / 0x940E SetPicCtrlDataEx / 0x940F DeleteMovieCustomPicCtrl / 0x9410 GetMoviePicCtrlCapability**；0x9520/0x9521 只在支持操作列表 |
| 白天 | 实测验证 0x940D：`[1,0,1]`→“STANDARD”（32B）；`[2,0,1]`→NEUTRAL；`[8,0,1]`→AUTO |
| 白天 | 0x9521 参数形态扫描（单参/2 参/3 参/5 参）→ 全 PNS/InvalidParameter；0x9520 扫描 0x101–0x10000 → 510 个 OK（只取低字节）；“高字节=服务ID”假设失败 |
| 白天 | 驱动切回 MTP（设备管理器 GUI 自动化）；MTP 恢复（WUDFWpdMtp，Shell 可见 D7500） |
| 白天 | 官方 SDK 示例 `Type0021Ctrl.exe` 管道驱动：Select Device → ID1 → “Source object is opened.” → 子菜单（Capture/SaveCameraSetting/…）；无“服务”概念 |
| 白天 | 驱动切回 WinUSB；盲扫 `0x9521 [0,x]` 准备；实测 1000–1050 次/秒 |
| 19:23:26 | 启动整夜盲扫（`overnight_scan.py --tag 9521_0p`）；约 944–1050 次/秒 |
| 20:57:12 | 在 x=0x5213C8 处 USB 掉线（Pipe error）；已扫约 5.31M，**0 命中**；state=0x520631 |
| 22:02:20 | 重启扫描（加电量监控），从 0x520631 续跑；相机不在 USB，每 3s 重试 |
| 22:04 | 连续 7 轮检查：相机仍不在 USB；goal 标记 blocked（等待用户开机/插线） |
| 22:49 | 整理并发布本仓库到 GitHub（私有） |
