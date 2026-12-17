"""Probe ops with parameters. Usage: probe_param.py <op_hex> <param1> [param2 ...]
Sends one operation with the given integer params, logs response, health-checks.
"""
import collections, collections.abc, os, sys, time

for _n in ("Sequence", "Mapping", "MutableMapping", "Iterable", "Callable", "Set", "MutableSet", "Hashable"):
    if not hasattr(collections, _n):
        setattr(collections, _n, getattr(collections.abc, _n))

import libusb_package
dll = libusb_package.find_library("libusb-1.0")
if dll:
    os.add_dll_directory(os.path.dirname(dll))

import usb.core, ptpy
from ptpy.ptp import Container

op = int(sys.argv[1], 16)
params = [int(x) for x in sys.argv[2:]]
LOG = r"C:\Users\owen\cc\8\camera\probe_param.log"

def log(s):
    print(s)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")

log("\n--- %s op=0x%04X params=%s ---" % (time.strftime("%H:%M:%S"), op, params))
be = libusb_package.get_libusb1_backend()
dev = usb.core.find(idVendor=0x04B0, idProduct=0x0440, backend=be)
if dev is None:
    log("camera not found"); raise SystemExit(1)
cls = ptpy.ptpy_factory(ptpy.USB, extension=ptpy.Nikon)
cam = cls(device=dev)
with cam.session():
    try:
        ptp = Container(OperationCode=op, SessionID=cam._session,
                        TransactionID=cam._transaction, Parameter=params)
        resp = cam.recv(ptp)
        log(str(resp)[:500])
    except Exception as e:
        log("probe error: %r" % (e,))
    try:
        info = cam.get_device_info()
        log("health OK model=%r" % (info.Model,))
    except Exception as e:
        log("health FAILED: %r" % (e,))
