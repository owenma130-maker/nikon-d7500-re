"""Classify the full pdc output: roles, strict MMIO windows, sub-patterns."""
import collections
import re

TEXT = r"C:\Users\owen\cc\8\pdc_all.txt"
t = open(TEXT, encoding="utf-8", errors="ignore").read()
blocks = [b for b in re.split(r"\n(?=// callconv:)", t) if "callconv" in b]
print("blocks:", len(blocks))

BITOP = re.compile(r"\b(bic|orr|eor)\b[^\n]*0x[0-9a-f]+", re.I)
POLL = re.compile(r"while \(|do \{", re.I)
ADDR = re.compile(r"0x(4[0-9a-f]{7})")
SVC = re.compile(r"\bsvc\b")
CP = re.compile(r"\b(mcr|mrc|mrs|msr|cpsid|isb)\b")


def role(b):
    if "goto 0x" in b and b.count("\n") < 6:
        return "thunk"
    if re.search(r"\bldrb|\bstrb", b) and ("while" in b or "do {" in b):
        return "memmove"
    if SVC.search(b):
        return "syscall"
    if CP.search(b):
        return "cp15/cache"
    addrs = {int(x, 16) for x in ADDR.findall(b)}
    if addrs and (BITOP.search(b) or POLL.search(b)):
        return "mmio-strict"
    if addrs:
        return "addr-ref"
    return "plain"


cats = collections.Counter(role(b) for b in blocks)
print("roles:", dict(cats))

# strict mmio windows
win = collections.Counter()
for b in blocks:
    if role(b) != "mmio-strict":
        continue
    for m in ADDR.findall(b):
        v = int(m, 16)
        if v % 4 == 0:
            win[v & 0xFFFF0000] += 1
print("\nstrict mmio windows:")
for w, c in win.most_common(10):
    print("   0x%08x : %d" % (w, c))

# sub-patterns in plain
sub = collections.Counter()
for b in blocks:
    if role(b) != "plain":
        continue
    if "while (true)" in b:
        sub["infinite-loop"] += 1
    elif re.search(r"\[r\d \+ 0x[0-9a-f]+\] = ", b):
        sub["field-store"] += 1
    elif re.search(r"= \[r\d \+ 0x[0-9a-f]+\]", b):
        sub["field-load"] += 1
    elif re.search(r"if \(.*== \d", b):
        sub["compare-branch"] += 1
    else:
        sub["other"] += 1
print("\nplain sub-patterns:", dict(sub))
