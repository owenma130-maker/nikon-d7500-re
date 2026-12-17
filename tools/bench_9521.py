"""Throughput benchmark for 0x9521 probes without per-probe health check."""
import collections, collections.abc, os, time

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

N = 2000
with cam.session():
    t0 = time.time()
    for i in range(N):
        ptp = Container(OperationCode=0x9521, SessionID=cam._session,
                        TransactionID=cam._transaction, Parameter=[0, i])
        r = cam.recv(ptp)
    dt = time.time() - t0
print("N", N, "seconds", round(dt, 2), "rate/s", round(N / dt, 1), "per probe ms", round(1000 * dt / N, 2))
