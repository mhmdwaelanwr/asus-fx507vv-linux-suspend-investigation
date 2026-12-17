import json
import pathlib
import socket
import subprocess
import tempfile
import time
import unittest
import os
import re

class GuestTest(unittest.TestCase):
    def test_boot_and_power_button(self):
        with tempfile.TemporaryDirectory() as directory:
            sock = str(pathlib.Path(directory) / "qmp")
            log = pathlib.Path(directory) / "serial.log"
            vm = subprocess.Popen(["qemu-system-x86_64", "-machine", "q35,accel=tcg", "-m", "512", "-display", "none", "-no-reboot", "-kernel", os.environ["GUEST_KERNEL"], "-initrd", os.environ["GUEST_INITRD"], "-append", "console=ttyS0 rdinit=/init panic=1", "-serial", f"file:{log}", "-qmp", f"unix:{sock},server=on,wait=off"])
            def wait_for(predicate, seconds):
                deadline = time.monotonic() + seconds
                while time.monotonic() < deadline:
                    if predicate():
                        return
                    if vm.poll() is not None:
                        break
                    time.sleep(.2)
                self.fail("Guest condition not met")
            def serial():
                return log.read_text(errors="replace") if log.exists() else ""
            # x86_64 input_event: type EV_KEY=1, code KEY_POWER=116, value=1.
            key = re.compile(r"01 00 74 00 01 00 00 00")
            try:
                wait_for(lambda: "POWERLAB_INPUT_READY" in serial(), 90)
                self.assertIn("POWERLAB_BOOT_READY", serial())
                time.sleep(2)
                self.assertNotRegex(serial(), key)
                with socket.socket(socket.AF_UNIX) as client:
                    client.settimeout(10)
                    client.connect(sock)
                    with client.makefile("rwb") as stream:
                        self.assertIn("QMP", json.loads(stream.readline()))
                        for i, name in enumerate(("qmp_capabilities", "system_powerdown")):
                            stream.write(json.dumps({"execute":name,"id":i}).encode()+b"\n")
                            stream.flush()
                            while True:
                                reply=json.loads(stream.readline())
                                if reply.get("id")==i:
                                    self.assertIn("return",reply)
                                    break
                wait_for(lambda: key.search(serial()), 20)
            finally:
                print(serial())
                vm.terminate()
                try:
                    vm.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    vm.kill()
                    vm.wait()

if __name__ == "__main__":
    unittest.main()
