"""Blind scan: 0x9521 with [0,x], x=0x80..0x10000, after 0x9520(0x11) enable."""
import collections, collections.abc, os

for _n in ("Sequence", "Mapping", "MutableMapping", "Iterable", "Callable", "Set", "MutableSet", "Hashable"):
    if not hasattr(collections, _n):
        setattr(collections, _n, getattr(collections.abc, _n))

import libusb_package
dll = libusb_package.find_library("libusb-1.0")
if dll:
    os.add_dll_directory(os.path.dirname(dll))

import usb.core, ptpy
from ptpy.ptp import Container

be = libusb_package.get_libusb1_backend()
dev = usb.core.find(idVendor=0x04B0, idProduct=0x0440, backend=be)
cls = ptpy.ptpy_factory(ptpy.USB, extension=ptpy.Nikon)
cam = cls(device=dev)

def call(op, params):
    ptp = Container(OperationCode=op, SessionID=cam._session,
                    TransactionID=cam._transaction, Parameter=params)
    r = cam.recv(ptp)
    return getattr(r, "ResponseCode", None)

with cam.session():
    print("enable:", call(0x9520, [0x11]))
    codes = collections.Counter()
    oks = []
    for x in range(0x80, 0x10001):
        try:
            rc = call(0x9521, [0, x])
        except Exception as e:
            codes["EXC"] += 1
            print("stop at", hex(x), repr(e)); break
        codes[str(rc)] += 1
        if str(rc) == "OK":
            oks.append(x)
    print(codes)
    print("OK values:", [hex(v) for v in oks[:100]], "count", len(oks))
    print("disable:", call(0x9520, [0x22]))
