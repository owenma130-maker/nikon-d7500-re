"""Pattern-based semantic classification of all pdc blocks (memory-map independent)."""
import collections
import re

t = ""
for f in (r"C:\Users\owen\cc\8\pdc_all.txt", r"C:\Users\owen\cc\8\pdc_tail.txt"):
    t += open(f, encoding="utf-8", errors="ignore").read()
blocks = [b for b in re.split(r"\n(?=// callconv:)", t) if "callconv" in b]
print("blocks:", len(blocks))

NAME = re.compile(r"void fcn\.([0-9a-f]{8})")


def classify(b):
    lines = b.splitlines()
    body = "\n".join(lines)
    # checksum / hash: xor or add inside a loop over bytes
    if re.search(r"\b(eor|add|adds)\b.*\b(ldrb|byte\) \[)", body) and "while" in body + "do {" or "do {" in body:
        if re.search(r"\beor\b", body) and "while" in body:
            return "checksum/xor"
    if re.search(r"while \(true\)", body) and re.search(r"\[r\d \+ 0x[0-9a-f]+\] == |\.\w+ = \[", body):
        pass
    # linked list: load next pointer from a struct field then loop
    if re.search(r"while \(true\)", body) and re.search(r"= \[r\d \+ 0x[0-9a-f]+\]", body):
        return "loop+field"
    if re.search(r"\bldrb\b", body) and ("while" in body or "do {" in body):
        return "byte-loop"
    if re.search(r"\b(mul|muls|smulbb|umull|udiv|sdiv)\b", body):
        return "arithmetic"
    if re.search(r"\b(bic|orr|eor)\b[^\n]*0x", body):
        return "bitfield"
    if re.search(r"if \(.*== \d", body) and body.count("if (") >= 3:
        return "multi-branch"
    if "swi" in body:
        return "syscall"
    return "other"


cats = collections.Counter(classify(b) for b in blocks)
for k, v in cats.most_common():
    print("  %-14s %d (%.1f%%)" % (k, v, 100 * v / len(blocks)))

# sample one checksum candidate
for b in blocks:
    if classify(b) == "checksum/xor":
        m = NAME.search(b)
        print("\nchecksum sample 0x" + m.group(1))
        print("\n".join(b.splitlines()[:16]))
        break
