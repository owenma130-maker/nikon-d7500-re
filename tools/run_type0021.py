import subprocess
import time

exe = r"C:\Users\owen\cc\8\camera\sdk_d7500\S-SDKD7500-008BF-ALLIN\Module\Win\Sample Program\Type0021_CtrlSample_Win\win\build\x64\Release\Type0021Ctrl.exe"
p = subprocess.Popen([exe], cwd=exe.rsplit("\\", 1)[0], stdin=subprocess.PIPE,
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)

def read_avail(wait=1.0):
    time.sleep(wait)
    out = []
    try:
        import msvcrt, os
        while msvcrt.kbhit():
            pass
    except Exception:
        pass
    # non-blocking read via select not on Windows; just readline with timeout using thread is complex.
    return None

p.stdin.write("1\n"); p.stdin.flush()
time.sleep(3)
try:
    p.stdin.write("0\n"); p.stdin.flush()
    time.sleep(1)
    p.stdin.write("0\n"); p.stdin.flush()
except Exception as e:
    print("write err", e)
time.sleep(2)
try:
    p.kill()
except Exception:
    pass
out = p.stdout.read()
print(out[:3000])
