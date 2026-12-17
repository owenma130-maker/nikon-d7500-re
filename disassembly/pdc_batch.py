"""Batch pdc for the top-indegree functions, grouped by chunk to amortise r2 startup."""
import collections
import json
import re
import subprocess
import sys

R2 = r"C:\Users\owen\cc\tools\radare2-6.2.6-w64\bin\radare2.exe"
FUNCS = r"C:\Users\owen\cc\8\r2_funcs.json"
OUT = r"C:\Users\owen\cc\8\pdc_top.txt"
TOP_N = 60

d = json.load(open(FUNCS))
d.sort(key=lambda f: -f.get("indegree", 0))
top = d[:TOP_N]

by_chunk = collections.defaultdict(list)
for f in top:
    by_chunk[f["chunk"]].append(f)

chunk_file = {
    "0x%08x" % (0x10000000 + i * 0x40000): r"C:\Users\owen\cc\8\c_%02d.bin" % i
    for i in range(13)
}
chunk_file["0x10340000"] = r"C:\Users\owen\cc\8\a_00.bin"

lines = []
for chunk, funcs in by_chunk.items():
    path = chunk_file.get(chunk)
    if not path:
        continue
    bits = 16 if chunk != "0x10340000" else 32
    cmds = "aaa; " + "; ".join("s 0x%08x; pdc" % f["addr"] for f in funcs)
    cmd = [R2, "-q", "-2", "-e", "scr.color=0", "-a", "arm", "-b", str(bits),
           "-m", chunk, "-c", cmds, path]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=1200).stdout
    except Exception as exc:
        lines.append("CHUNK %s FAILED %s" % (chunk, exc))
        continue
    lines.append("\n===== CHUNK %s =====" % chunk)
    lines.append(out)

open(OUT, "w", encoding="utf-8").write("\n".join(lines))
print("wrote", OUT)

text = "\n".join(lines)
blocks = re.split(r"\n(?=// callconv:)", text)
print("pdc blocks:", len(blocks))


def classify(b):
    if "goto 0x" in b and b.count("\n") < 6:
        return "thunk"
    if re.search(r"\bldrb|\bstrb", b) and ("while" in b or "do {" in b):
        return "memmove/string"
    if re.search(r"\[0x400[0-9a-f]{5}\]", b) or re.search(r"0x400[0-9a-f]{5}", b):
        return "mmio"
    if re.search(r"lock|unlock", b, re.I):
        return "lock"
    if "svc" in b:
        return "syscall"
    return "logic"


cats = collections.Counter(classify(b) for b in blocks if "callconv" in b)
print("classification:", dict(cats))
