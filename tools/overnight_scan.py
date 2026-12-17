"""Overnight blind scanner for 0x9521 (and optionally 0x9520).

Usage: python overnight_scan.py --op 0x9521 --params "0,p" --start 0x10001 --end 0xFFFFFFFF
- Reconnects on USB error; resumes from statefile.
- Writes progress every 5000 probes + hits (non-PNS/InvalidParameter) immediately.
- Logs rate + ETA.
"""
import argparse
import collections
import collections.abc
import os
import time
import traceback

for _n in ("Sequence", "Mapping", "MutableMapping", "Iterable", "Callable", "Set", "MutableSet", "Hashable"):
    if not hasattr(collections, _n):
        setattr(collections, _n, getattr(collections.abc, _n))

import libusb_package
_dll = libusb_package.find_library("libusb-1.0")
if _dll:
    os.add_dll_directory(os.path.dirname(_dll))

import usb.core
import ptpy
from ptpy.ptp import Container

BASE = r"C:\Users\owen\cc\8\d7500\scan_overnight"
os.makedirs(BASE, exist_ok=True)


def connect():
    be = libusb_package.get_libusb1_backend()
    dev = usb.core.find(idVendor=0x04B0, idProduct=0x0440, backend=be)
    if dev is None:
        return None
    cls = ptpy.ptpy_factory(ptpy.USB, extension=ptpy.Nikon)
    try:
        cam = cls(device=dev)
    except Exception:
        return None
    return cam


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--op", default="0x9521")
    ap.add_argument("--params", default="0,p")
    ap.add_argument("--start", default="0x10001")
    ap.add_argument("--end", default="0xFFFFFFFF")
    ap.add_argument("--tag", default="")
    args = ap.parse_args()
    op = int(args.op, 0)
    start = int(args.start, 0)
    end = int(args.end, 0)
    tag = args.tag or ("%04x_%s_%08x" % (op, args.params.replace(",", "_"), start))
    statef = os.path.join(BASE, tag + ".state")
    logf = os.path.join(BASE, tag + ".log")
    hitsf = os.path.join(BASE, tag + ".hits")

    x = start
    if os.path.exists(statef):
        try:
            x = int(open(statef).read().strip())
        except Exception:
            pass

    def log(s):
        line = "%s %s" % (time.strftime("%H:%M:%S"), s)
        with open(logf, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    log("START op=0x%04X params=%s start=0x%X end=0x%X" % (op, args.params, x, end))
    total = 0
    t0 = time.time()
    cam = None
    session = None
    battf = os.path.join(BASE, "battery.log")
    last_batt = 0.0

    def read_battery():
        nonlocal last_batt
        if time.time() - last_batt < 180:
            return
        last_batt = time.time()
        try:
            v = cam.get_device_prop_value("BatteryLevel")
            with open(battf, "a", encoding="utf-8") as f:
                f.write("%s\t0x%X\t%r\n" % (time.strftime("%H:%M:%S"), x, v))
            log("BATTERY %r at x=0x%X" % (v, x))
        except Exception as e:
            log("battery read failed: %r" % (e,))
    while x <= end:
        if cam is None:
            cam = connect()
            if cam is None:
                log("connect failed; retry in 3s")
                time.sleep(3)
                continue
            try:
                session = cam.session()
                session.__enter__()
            except Exception as e:
                log("session open failed: %r" % (e,))
                cam = None
                time.sleep(3)
                continue
            log("connected/session open at 0x%X" % x)
            read_battery()
        params = [x if p == "p" else int(p, 0) for p in args.params.split(",")]
        try:
            ptp = Container(OperationCode=op, SessionID=cam._session,
                            TransactionID=cam._transaction, Parameter=params)
            r = cam.recv(ptp)
            rc = str(getattr(r, "ResponseCode", None))
            if rc not in ("ParameterNotSupported", "InvalidParameter"):
                with open(hitsf, "a", encoding="utf-8") as f:
                    f.write("%s\t0x%X\t%s\n" % (time.strftime("%H:%M:%S"), x, rc))
                log("HIT 0x%X rc=%s" % (x, rc))
            total += 1
            read_battery()
            x += 1
            if total % 5000 == 0:
                el = time.time() - t0
                rate = total / el if el > 0 else 0
                eta_h = (end - x) / rate / 3600 if rate else float("inf")
                open(statef, "w").write(str(x))
                log("progress x=0x%X total=%d rate=%.0f/s elapsed=%.1fmin ETA=%.2fh" % (x, total, rate, el / 60, eta_h))
        except Exception as e:
            log("probe error at 0x%X: %r -- reconnecting" % (x, e))
            try:
                if session is not None:
                    session.__exit__(None, None, None)
            except Exception:
                pass
            try:
                cam._shutdown() if hasattr(cam, "_shutdown") else None
            except Exception:
                pass
            cam = None
            time.sleep(2)
    open(statef, "w").write(str(x))
    log("DONE x=0x%X total=%d" % (x, total))


if __name__ == "__main__":
    main()
