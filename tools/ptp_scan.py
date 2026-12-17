#!/usr/bin/env python3
"""ptp_scan.py - compact PTP parameter scanner for D7500 (read-only / approved probes only).

Usage:
  python ptp_scan.py --op 0x940D --start 0 --end 0x400
  python ptp_scan.py --op 0x9520 --values 0x11,0x22 --params "p,0"
  python ptp_scan.py --op 0x9410 --range 0x41-0x100 --params "p"

- One USB session per run (fast; no per-value process start).
- Full results go to d7500/ptp_scan_log/<op>_<params>.log (append, resumable:
  values already present in the log are skipped on reruns).
- Console output is compact: only OK values + a per-response-code summary.
- Health check after every probe; stops on first time-out / lost link.
"""
import argparse
import collections
import collections.abc
import os
import sys
import time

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

LOG_DIR = r"C:\Users\owen\cc\8\d7500\ptp_scan_log"
os.makedirs(LOG_DIR, exist_ok=True)


def connect():
    be = libusb_package.get_libusb1_backend()
    dev = usb.core.find(idVendor=0x04B0, idProduct=0x0440, backend=be)
    if dev is None:
        raise SystemExit("camera not found on USB")
    cls = ptpy.ptpy_factory(ptpy.USB, extension=ptpy.Nikon)
    return cls(device=dev)


def parse_values(opts):
    if opts.values:
        return [int(x, 0) for x in opts.values.split(",")]
    if opts.range:
        a, b = opts.range.split("-")
        return list(range(int(a, 0), int(b, 0) + 1))
    return list(range(opts.start, opts.end + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--op", required=True)
    ap.add_argument("--range", help="hex/dec a-b inclusive")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=0)
    ap.add_argument("--values", help="comma separated")
    ap.add_argument("--params", default="p", help="param template, p = scanned value (default 'p')")
    opts = ap.parse_args()

    op = int(opts.op, 0)
    vals = parse_values(opts)
    tag = "%04x_%s" % (op, opts.params.replace(",", "_"))
    logpath = os.path.join(LOG_DIR, tag + ".log")

    # resume: skip values already scanned (OK or any rc) in the log
    done = {}
    if os.path.exists(logpath):
        for line in open(logpath, encoding="utf-8"):
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 3 and parts[0] == "R":
                done[int(parts[1], 16)] = parts[2]

    todo = [v for v in vals if v not in done]
    print("op=0x%04X params=%s total=%d done=%d todo=%d" % (op, opts.params, len(vals), len(done), len(todo)))
    if not todo:
        return

    cam = connect()
    counts = collections.Counter()
    okvals = []
    with cam.session():
        with open(logpath, "a", encoding="utf-8") as log:
            for v in todo:
                params = [v if p == "p" else int(p, 0) for p in opts.params.split(",")]
                ptp = Container(OperationCode=op, SessionID=cam._session,
                                TransactionID=cam._transaction, Parameter=params)
                try:
                    resp = cam.recv(ptp)
                    rc = str(getattr(resp, "ResponseCode", None))
                    d = getattr(resp, "Data", None)
                    log.write("R\t0x%04X\t%s\t%s\n" % (v, rc, (bytes(d)[:96].hex() if d is not None else "")))
                    counts[rc] += 1
                    if rc == "OK":
                        okvals.append(v)
                except Exception as e:
                    log.write("E\t0x%04X\t%r\n" % (v, e))
                    counts["EXC"] += 1
                    break
                try:
                    cam.get_device_info()
                except Exception as e:
                    log.write("H\t0x%04X\t%r\n" % (v, e))
                    counts["HEALTH_FAIL"] += 1
                    break
    print("summary:", dict(counts))
    if okvals:
        print("OK values:", " ".join("0x%04X" % x for x in okvals[:200]))
        if len(okvals) > 200:
            print("... and", len(okvals) - 200, "more")
    print("log:", logpath)


if __name__ == "__main__":
    main()
