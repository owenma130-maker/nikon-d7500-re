# 盲扫方法论与工具（D7500 PTP 探测）

日期：2026-12-17

## 一、工具

`camera/ptp_scan.py` —— 单 USB 会话、可续跑、压缩输出的参数扫描器。

```bat
python ptp_scan.py --op 0x940D --range 0x101-0x400
python ptp_scan.py --op 0x9520 --start 0 --end 0x40
python ptp_scan.py --op 0x9520 --values 0x11,0x22 --params "p,0"
```

- **一个会话完成全部探测**（不逐个起进程，快、省时）
- 控制台只输出：总数/已完成数 + **每个返回码的计数** + **只列 OK 值**
- 全量结果写 `d7500/ptp_scan_log/<op>_<params>.log`（`R<TAB>value<TAB>rc<TAB>data`）
- **可续跑**：重跑同一命令会跳过日志里已完成的值
- 每次探测后健康检查；超时/掉线立刻停（不继续发）
- `--params` 模板：`p` = 被扫描值；可写 `p,0`、`0,p` 等

## 二、探测流程（每次）

1. `python ptp_scan.py ...` 看 summary 和 OK 值
2. 只有出现 **新 OK 值** 才需要进一步看（此时看 log 的 data 列）
3. 如果 summary 全是 InvalidParameter / ParameterNotSupported → 该范围无效，继续下一段
4. 出现超时/HEALTH_FAIL → 停；重连（`recover_link.py`）后继续下一段

## 三、省 token 原则

- 默认**不打印**每个值的结果（只写文件 + 汇总）
- 范围扫描一律用 `--range`，不要一条条手工发
- 相同 opt+params 的日志可续跑，避免重复扫
- 发现 OK 后，只针对 OK 值细查 data（≤96 字节 hex）

## 四、安全边界

- 只做用户已批准的类型：不写固件、不刷机、不改持久数据
- 已知会卡/有副作用的不扫：`0x940E`（无参数会卡通道）
- 写入/动作类操作（如 0x9420 SaveCameraSetting、0x940C CancelImagesInSDRAM）不碰
- 任何可能持久改设置的探测：先向用户报告风险并等批准

## 五、已知参数域（截至 2026-12-17）

| opcode | 已知合法参数 |
|---|---|
| 0x9410 | 1–8、0x65–0x68、0xC9–0xD1（均返回 39 字节） |
| 0x9520 | (0x11,0) / (0x22,0) / 单参 0x11、0x22；语义来自 Z7 II：0x11 启用/0x22 关闭服务标志 |
| 0x940D | 单参 0–0x400 无 OK（0x500–0x510 亦 ParameterNotSupported） |
| 0x940F | 单参 0–0x400 无 OK |
| 0x9521 | 单参 0–0x400 无 OK（[0] 报 ParameterNotSupported；启用服务后亦然） |
