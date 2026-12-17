"""One-shot read-only probe of Nikon GetEventEx (0x941C) via raw PTP container."""
import collections, collections.abc, os, traceback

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
    print("session open; sending 0x941C GetEventEx ...")
    ptp = Container(OperationCode=0x941C, SessionID=cam._session,
                    TransactionID=cam._transaction, Parameter=[])
    try:
        resp = cam.recv(ptp)
        print("response:", str(resp)[:600])
        d = getattr(resp, "Data", None)
        if d is not None:
            print("data len:", len(d))
            print("data hex:", bytes(d)[:128].hex())
    except Exception as e:
        print("0x941C call failed:", repr(e))
        traceback.print_exc(limit=3)
