"""Complete small-range blind shapes for 0x9521 with service enabled."""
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
    shapes = {
        "[0,x,0]": lambda x: [0, x, 0],
        "[x,0,0]": lambda x: [x, 0, 0],
        "[0,0,0,x]": lambda x: [0, 0, 0, x],
        "[0,x,0,0]": lambda x: [0, x, 0, 0],
    }
    for name, mk in shapes.items():
        c = collections.Counter(); oks = []
        for x in range(0, 0x101):
            rc = call(0x9521, mk(x)); c[str(rc)] += 1
            if str(rc) == "OK": oks.append(x)
        print(name, dict(c), "OK:", [hex(v) for v in oks[:20]])
    print("disable:", call(0x9520, [0x22]))
