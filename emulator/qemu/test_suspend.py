"""Bounded guest-only probe; a return alone does not identify the wake source."""
import pathlib
import subprocess
import time
import re

log = pathlib.Path("suspend-serial.log")
log.write_text("")
with subprocess.Popen([
    "qemu-system-x86_64", "-machine", "q35,accel=tcg", "-m", "512",
    "-display", "none", "-no-reboot", "-kernel", "guest-kernel",
    "-initrd", "guest-initrd.gz", "-append", "console=ttyS0 rdinit=/init panic=1",
    "-serial", f"file:{log}", "-monitor", "none",
]) as vm:
    try:
        deadline = time.monotonic() + 100
        while time.monotonic() < deadline and vm.poll() is None:
            if "POWERLAB_PROBE_END" in log.read_text(errors="replace"):
                break
            time.sleep(0.2)
    finally:
        vm.terminate()
        try:
            vm.wait(timeout=5)
        except subprocess.TimeoutExpired:
            vm.kill()
            vm.wait()
serial = log.read_text(errors="replace")
print(serial)
for marker in ("POWERLAB_RTC_ARMED", "POWERLAB_SUSPEND_ENTER", "PM: suspend entry (s2idle)", "PM: suspend exit", "POWERLAB_SUSPEND_RETURN"):
    if marker not in serial:
        raise SystemExit(f"Missing evidence: {marker}")
entry = re.search(r"\[\s*(\d+\.\d+)\] PM: suspend entry", serial)
exit_ = re.search(r"\[\s*(\d+\.\d+)\] PM: suspend exit", serial)
if entry and exit_:
    print("Guest kernel timestamp delta:", float(exit_.group(1))-float(entry.group(1)))
print("Suspend/return observed; RTC attribution requires further controls.")
