"""Batch pdc for top-300 functions; extract MMIO addresses and classify."""
import collections
import json
import re
import subprocess

R2 = r"C:\Users\owen\cc\tools\radare2-6.2.6-w64\bin\radare2.exe"
FUNCS = r"C:\Users\owen\cc\8\r2_funcs.json"
OUT = r"C:\Users\owen\cc\8\pdc_top300.txt"
TOP_N = 300
PER_SESSION = 40

d = json.load(open(FUNCS))
d.sort(key=lambda f: -f.get("indegree", 0))
top = d[:TOP_N]

chunk_file = {"0x%08x" % (0x10000000 + i * 0x40000): r"C:\Users\owen\cc\8\c_%02d.bin" % i
              for i in range(13)}
chunk_file["0x10340000"] = r"C:\Users\owen\cc\8\a_00.bin"

by_chunk = collections.defaultdict(list)
for f in top:
    by_chunk[f["chunk"]].append(f)

allout = []
for chunk, funcs in by_chunk.items():
    path = chunk_file.get(chunk)
    if not path:
        continue
    bits = 16 if chunk != "0x10340000" else 32
    for i in range(0, len(funcs), PER_SESSION):
        part = funcs[i:i + PER_SESSION]
        cmds = "aaa; " + "; ".join("s 0x%08x; pdc" % f["addr"] for f in part)
        cmd = [R2, "-q", "-2", "-e", "scr.color=0", "-a", "arm", "-b", str(bits),
               "-m", chunk, "-c", cmds, path]
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=1800).stdout
        except Exception as exc:
            print("fail", chunk, i, exc, flush=True)
            continue
        allout.append(out)
        print("chunk %s part %d done (%d funcs)" % (chunk, i, len(part)), flush=True)

text = "\n".join(allout)
open(OUT, "w", encoding="utf-8").write(text)
blocks = [b for b in re.split(r"\n(?=// callconv:)", text) if "callconv" in b]
print("blocks:", len(blocks))


def classify(b):
    if "goto 0x" in b and b.count("\n") < 6:
        return "thunk"
    if re.search(r"\bldrb|\bstrb", b) and ("while" in b or "do {" in b):
        return "memmove"
    if re.search(r"0x400[0-9a-f]{5}", b):
        return "mmio"
    if "svc" in b:
        return "syscall"
    return "logic"


cats = collections.Counter(classify(b) for b in blocks)
print("classification:", dict(cats))

win = collections.Counter()
for b in blocks:
    for m in re.findall(r"0x(4[0-9a-f]{7})", b):
        v = int(m, 16)
        if v % 4 == 0:
            win[v & 0xFFFF0000] += 1
print("top MMIO windows:")
for w, c in win.most_common(10):
    print("   0x%08x : %d refs" % (w, c))
