"""Read-only: Nikon GetVendorPropCodes (0x90CA), no params, data in."""
import collections, collections.abc, os, traceback, struct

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

with cam.session():
    ptp = Container(OperationCode='GetVendorPropCodes', SessionID=cam._session,
                    TransactionID=cam._transaction, Parameter=[])
    try:
        resp = cam.recv(ptp)
        print("ResponseCode:", getattr(resp, "ResponseCode", None))
        d = bytes(getattr(resp, "Data", b""))
        print("data len:", len(d))
        print("head hex:", d[:64].hex())
        # try u16 LE list
        vals = list(struct.unpack_from("<%dH" % (len(d)//2), d)) if len(d) >= 2 else []
        print("u16 count:", len(vals))
        print("u16[:80]:", [hex(v) for v in vals[:80]])
    except Exception as e:
        print("call failed:", repr(e))
        traceback.print_exc(limit=3)
