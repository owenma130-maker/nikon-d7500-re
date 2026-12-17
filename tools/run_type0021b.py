import subprocess
import time

exe = r"C:\Users\owen\cc\8\camera\sdk_d7500\S-SDKD7500-008BF-ALLIN\Module\Win\Sample Program\Type0021_CtrlSample_Win\win\build\x64\Release\Type0021Ctrl.exe"
p = subprocess.Popen([exe], cwd=exe.rsplit("\\", 1)[0], stdin=subprocess.PIPE,
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
seq = ["1", "1", "2", "0", "0", "0"]
for s in seq:
    try:
        p.stdin.write(s + "\n"); p.stdin.flush()
    except Exception as e:
        print("write err", e); break
    time.sleep(2.5)
try:
    p.stdin.write("0\n0\n"); p.stdin.flush()
except Exception:
    pass
time.sleep(1.5)
try:
    p.kill()
except Exception:
    pass
out = p.stdout.read()
print(out[:5000])
