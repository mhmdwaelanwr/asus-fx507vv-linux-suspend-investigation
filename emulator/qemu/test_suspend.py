"""Diagnostic matrix; no host suspend and no causal attribution from return alone."""
import pathlib
import subprocess
import time
import re
import socket
import json
import tempfile

failed = False
for name, awake, extra in (
    ("awake", True, []),
    ("awake-noalarm", True, []),
    ("hpet", False, []),
    ("no-hpet", False, ["-no-hpet"]),
    ("power-button", False, []),
):
    log = pathlib.Path(f"suspend-serial-{name}.log")
    log.write_text("")
    cmdline = "console=ttyS0 rdinit=/init panic=1 no_console_suspend"
    if awake:
        cmdline += " powerlab.awake"
    if name == "awake-noalarm":
        cmdline += " powerlab.noalarm"
    qmpdir = tempfile.TemporaryDirectory()
    sock = str(pathlib.Path(qmpdir.name) / "qmp")
    injected = False
    with subprocess.Popen([
        "qemu-system-x86_64", "-machine", "q35,accel=tcg", "-m", "512",
        "-display", "none", "-no-reboot", "-kernel", "guest-kernel",
        "-initrd", "guest-initrd.gz", "-append", cmdline,
        "-serial", f"file:{log}", "-monitor", "none", "-qmp", f"unix:{sock},server=on,wait=off", *extra,
    ]) as vm:
        try:
            deadline = time.monotonic() + (45 if awake else 100)
            while time.monotonic() < deadline and vm.poll() is None:
                current = log.read_text(errors="replace")
                if name == "power-button" and not injected and "PM: suspend entry (s2idle)" in current:
                    time.sleep(2)
                    with socket.socket(socket.AF_UNIX) as client:
                        client.settimeout(10)
                        client.connect(sock)
                        with client.makefile("rwb") as stream:
                            assert "QMP" in json.loads(stream.readline())
                            for i, command in enumerate(("qmp_capabilities", "system_powerdown")):
                                stream.write(json.dumps({"execute": command, "id": i}).encode()+b"\n")
                                stream.flush()
                                while True:
                                    reply = json.loads(stream.readline())
                                    if reply.get("id") == i:
                                        print(name, command, reply, flush=True)
                                        assert "return" in reply
                                        break
                    injected = True
                if "POWERLAB_PROBE_END" in current:
                    break
                time.sleep(0.2)
        finally:
            vm.terminate()
            try:
                vm.wait(timeout=5)
            except subprocess.TimeoutExpired:
                vm.kill()
                vm.wait()
    qmpdir.cleanup()
    serial = log.read_text(errors="replace")
    print(f"=== {name} ===\n{serial}", flush=True)
    if awake:
        markers = ("POWERLAB_RTC_UNARMED" if name == "awake-noalarm" else "POWERLAB_RTC_ARMED", "POWERLAB_IRQ_BEFORE", "POWERLAB_IRQ_AFTER", "POWERLAB_PROBE_END")
    else:
        markers = ("POWERLAB_RTC_ARMED", "PM: suspend entry (s2idle)", "PM: suspend exit", "POWERLAB_SUSPEND_RETURN")
    missing = [marker for marker in markers if marker not in serial]
    print(f"{name}: missing={missing}", flush=True)
    failed |= bool(missing) or (name == "power-button" and not injected)
raise SystemExit(int(failed))
