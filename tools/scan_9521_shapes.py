"""Scan 0x9521 parameter shapes with service flag enabled (0x9520 0x11)."""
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
    return getattr(r, "ResponseCode", None), getattr(r, "Data", None)

with cam.session():
    print("enable:", call(0x9520, [0x11])[0])
    for name, mk in (
        ("[0,x]", lambda x: [0, x]),
        ("[0,0,x]", lambda x: [0, 0, x]),
        ("[x,0]", lambda x: [x, 0]),
        ("[0,x,0]", lambda x: [0, x, 0]),
    ):
        codes = {}
        for x in range(0, 0x80):
            try:
                rc, _ = call(0x9521, mk(x))
            except Exception as e:
                codes["EXC:%r" % e] = codes.get("EXC:%r" % e, 0) + 1
                break
            codes[str(rc)] = codes.get(str(rc), 0) + 1
        print(name, codes)
    print("disable:", call(0x9520, [0x22])[0])
