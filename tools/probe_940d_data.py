"""Get 0x940D GetPicCtrlDataEx data ([item, defaultflag, shootingmode])."""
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
outdir = r"C:\Users\owen\cc\8\d7500\ptp_940d"
os.makedirs(outdir, exist_ok=True)
with cam.session():
    for params in ([1, 0, 1], [1, 1, 1], [2, 0, 1], [8, 0, 1]):
        ptp = Container(OperationCode=0x940D, SessionID=cam._session,
                        TransactionID=cam._transaction, Parameter=params)
        r = cam.recv(ptp)
        d = bytes(getattr(r, "Data", b"") or b"")
        print(params, "rc=", getattr(r, "ResponseCode", None), "len=", len(d), "head=", d[:32].hex())
        open(os.path.join(outdir, "p%d_%d_%d.bin" % tuple(params)), "wb").write(d)
