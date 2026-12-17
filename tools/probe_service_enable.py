"""Follow Z7II semantics: 0x9520(0x11)=enable, 0x9521(P1=0)=query data block, 0x9520(0x22)=disable."""
import collections, collections.abc, os

for _n in ("Sequence","Mapping","MutableMapping","Iterable","Callable","Set","MutableSet","Hashable"):
    if not hasattr(collections,_n): setattr(collections,_n,getattr(collections.abc,_n))

import libusb_package
dll=libusb_package.find_library("libusb-1.0")
if dll: os.add_dll_directory(os.path.dirname(dll))
import usb.core, ptpy
from ptpy.ptp import Container

be=libusb_package.get_libusb1_backend()
dev=usb.core.find(idVendor=0x04B0,idProduct=0x0440,backend=be)
cls=ptpy.ptpy_factory(ptpy.USB, extension=ptpy.Nikon)
cam=cls(device=dev)

def call(op, params):
    ptp=Container(OperationCode=op, SessionID=cam._session, TransactionID=cam._transaction, Parameter=params)
    r=cam.recv(ptp)
    d=getattr(r,'Data',None)
    print("0x%04X %s -> rc=%r data=%s" % (op, params, getattr(r,'ResponseCode',None),
          (bytes(d)[:64].hex() if d is not None else None)))
    return r

with cam.session():
    call(0x9520, [0x11])          # enable service flag
    call(0x9521, [0])             # query data block, P1=0
    call(0x9521, [0, 0])
    call(0x9521, [0, 0, 0])
    call(0x9520, [0x22])          # disable
