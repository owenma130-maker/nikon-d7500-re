"""Approved probes: one no-param PTP command at a time, health-check after each.

Approved by user: "1这种卡住能重启恢复的一律同意" -> unknown no-param probes 0x9520,
0x9521, 0x940D-0x9410. Worst case assumed restart-recoverable.
"""
import collections, collections.abc, os, sys, time, traceback

for _n in ("Sequence", "Mapping", "MutableMapping", "Iterable", "Callable", "Set", "MutableSet", "Hashable"):
    if not hasattr(collections, _n):
        setattr(collections, _n, getattr(collections.abc, _n))

import libusb_package
dll = libusb_package.find_library("libusb-1.0")
if dll:
    os.add_dll_directory(os.path.dirname(dll))

import usb.core, ptpy
from ptpy.ptp import Container

LOG = r"C:\Users\owen\cc\8\camera\probe_unknown.log"
OPS = [0x9520, 0x9521, 0x940D, 0x940E, 0x940F, 0x9410]

def log(s):
    print(s)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")

def connect():
    be = libusb_package.get_libusb1_backend()
    dev = usb.core.find(idVendor=0x04B0, idProduct=0x0440, backend=be)
    if dev is None:
        raise RuntimeError("camera not found on USB")
    cls = ptpy.ptpy_factory(ptpy.USB, extension=ptpy.Nikon)
    return cls(device=dev)

open(LOG, "w", encoding="utf-8").write("probe_unknown start %s\n" % time.strftime("%H:%M:%S"))
cam = connect()
with cam.session():
    info = cam.get_device_info()
    log("health baseline: model=%r ver=%r" % (info.Model, info.DeviceVersion))
    for op in OPS:
        log("\n=== probe 0x%04X (no params) ===" % op)
        try:
            ptp = Container(OperationCode=op, SessionID=cam._session,
                            TransactionID=cam._transaction, Parameter=[])
            resp = cam.recv(ptp)
            rc = getattr(resp, "ResponseCode", None)
            d = getattr(resp, "Data", None)
            par = getattr(resp, "Parameter", None)
            log("  response: %s" % (str(resp)[:500]))
            log("  rc=%r data_len=%s param=%r" % (rc, (len(d) if d is not None else None), par))
        except Exception as e:
            log("  probe error: %r" % (e,))
        # health check
        try:
            info = cam.get_device_info()
            log("  health OK (model=%r)" % (info.Model,))
        except Exception as e:
            log("  health FAILED: %r -- STOP" % (e,))
            break
log("\ndone")
