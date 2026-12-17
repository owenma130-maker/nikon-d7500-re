"""Per-opcode probe with health check; ops from argv (hex), e.g. 940E 940F 9410."""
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

LOG = r"C:\Users\owen\cc\8\camera\probe_unknown2.log"
OPS = [int(a, 16) for a in sys.argv[1:]]

def log(s):
    print(s)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")

open(LOG, "a", encoding="utf-8").write("\n--- run %s ops=%s ---\n" % (time.strftime("%H:%M:%S"), [hex(o) for o in OPS]))
be = libusb_package.get_libusb1_backend()
dev = usb.core.find(idVendor=0x04B0, idProduct=0x0440, backend=be)
cls = ptpy.ptpy_factory(ptpy.USB, extension=ptpy.Nikon)
cam = cls(device=dev)
with cam.session():
    info = cam.get_device_info()
    log("health baseline: %r %r" % (info.Model, info.DeviceVersion))
    for op in OPS:
        log("=== probe 0x%04X ===" % op)
        try:
            ptp = Container(OperationCode=op, SessionID=cam._session,
                            TransactionID=cam._transaction, Parameter=[])
            resp = cam.recv(ptp)
            log("  %s" % (str(resp)[:400]))
        except Exception as e:
            log("  probe error: %r" % (e,))
        try:
            info = cam.get_device_info()
            log("  health OK")
        except Exception as e:
            log("  health FAILED: %r -- STOP" % (e,))
            break
log("done")
