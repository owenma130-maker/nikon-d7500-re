"""Run pdc over all r2-discovered functions (size<=4096), saving text for classification."""
import collections
import json
import subprocess
import sys

R2 = r"C:\Users\owen\cc\tools\radare2-6.2.6-w64\bin\radare2.exe"
FUNCS = r"C:\Users\owen\cc\8\r2_funcs.json"
OUT = r"C:\Users\owen\cc\8\pdc_all.txt"
PER_SESSION = 50
MAX_SIZE = 4096

d = json.load(open(FUNCS))
keep = [f for f in d if 0 < f.get("size", 0) <= MAX_SIZE]
print("functions to decompile:", len(keep), flush=True)

chunk_file = {"0x%08x" % (0x10000000 + i * 0x40000): r"C:\Users\owen\cc\8\c_%02d.bin" % i
              for i in range(13)}
chunk_file["0x10340000"] = r"C:\Users\owen\cc\8\a_00.bin"

by_chunk = collections.defaultdict(list)
for f in keep:
    by_chunk[f["chunk"]].append(f)

fh = open(OUT, "w", encoding="utf-8")
done = 0
for chunk, funcs in sorted(by_chunk.items()):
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
        fh.write(out)
        done += len(part)
        if done % 500 < PER_SESSION:
            print("done %d / %d" % (done, len(keep)), flush=True)

fh.close()
print("FINISHED", done, flush=True)
