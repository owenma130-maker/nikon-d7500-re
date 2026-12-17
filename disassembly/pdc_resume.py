"""Resume pdc over functions not yet present in pdc_all.txt, with a progress log."""
import collections
import json
import os
import re
import subprocess
import sys

R2 = r"C:\Users\owen\cc\tools\radare2-6.2.6-w64\bin\radare2.exe"
FUNCS = r"C:\Users\owen\cc\8\r2_funcs.json"
OUT = r"C:\Users\owen\cc\8\pdc_all.txt"
LOG = r"C:\Users\owen\cc\8\pdc_progress.log"
PER_SESSION = 40
MAX_SIZE = 2048

existing = set()
if os.path.exists(OUT):
    txt = open(OUT, encoding="utf-8", errors="ignore").read()
    existing = {int(m, 16) for m in re.findall(r"fcn\.([0-9a-f]{8})", txt)}
print("already decompiled:", len(existing), flush=True)

d = json.load(open(FUNCS))
todo = [f for f in d if 0 < f.get("size", 0) <= MAX_SIZE and f["addr"] not in existing]
print("remaining:", len(todo), flush=True)

chunk_file = {"0x%08x" % (0x10000000 + i * 0x40000): r"C:\Users\owen\cc\8\c_%02d.bin" % i
              for i in range(13)}
chunk_file["0x10340000"] = r"C:\Users\owen\cc\8\a_00.bin"

by_chunk = collections.defaultdict(list)
for f in todo:
    by_chunk[f["chunk"]].append(f)

log = open(LOG, "w", encoding="utf-8")
fh = open(OUT, "a", encoding="utf-8")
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
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=600).stdout
        except Exception as exc:
            log.write("fail %s %d %s\n" % (chunk, i, exc))
            log.flush()
            continue
        fh.write(out)
        fh.flush()
        done += len(part)
        log.write("done %d/%d chunk=%s\n" % (done, len(todo), chunk))
        log.flush()

fh.close()
log.write("FINISHED %d\n" % done)
log.close()
print("FINISHED", done, flush=True)
