"""Try service-id hypothesis: enable with (h<<8)|0x11, then query 0x9521 with [h]."""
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
    codes = collections.Counter()
    found = []
    for h in range(0, 0x100):
        en, _ = call(0x9520, [(h << 8) | 0x11])
        rc, d = call(0x9521, [h])
        dis, _ = call(0x9520, [(h << 8) | 0x22])
        key = (str(en), str(rc), str(dis))
        codes[key] += 1
        if str(rc) != "ParameterNotSupported" and str(rc) != "InvalidParameter":
            found.append((hex(h), str(rc), (bytes(d).hex() if d else "")))
    for k, v in codes.items():
        print(k, v)
    print("interesting:", found[:30])
