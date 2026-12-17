"""QEMU Q35 QMP smoke test; no guest or physical wake validation."""
import json
import pathlib
import socket
import subprocess
import tempfile
import time
import unittest

class QmpSmokeTest(unittest.TestCase):
    def test_powerdown_command(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(pathlib.Path(directory) / "qmp.sock")
            with subprocess.Popen(["qemu-system-x86_64", "-machine", "q35,accel=tcg", "-m", "128", "-nodefaults", "-display", "none", "-S", "-qmp", f"unix:{path},server=on,wait=off"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE) as vm:
                try:
                    with socket.socket(socket.AF_UNIX) as client:
                        client.settimeout(10)
                        deadline = time.monotonic() + 10
                        while True:
                            try:
                                client.connect(path)
                                break
                            except (FileNotFoundError, ConnectionRefusedError):
                                if vm.poll() is not None or time.monotonic() >= deadline:
                                    raise
                                time.sleep(0.1)
                        with client.makefile("rwb") as stream:
                            greeting = json.loads(stream.readline())
                            self.assertIn("QMP", greeting)
                            def command(name, ident):
                                stream.write(json.dumps({"execute": name, "id": ident}).encode() + b"\n")
                                stream.flush()
                                while True:
                                    response = json.loads(stream.readline())
                                    print(response)
                                    if response.get("id") == ident:
                                        return response
                            self.assertIn("return", command("qmp_capabilities", 1))
                            self.assertIn("return", command("query-status", 2))
                            self.assertIn("return", command("system_powerdown", 3))
                            self.assertIn("error", command("nonexistent_research_command", 4))
                finally:
                    vm.terminate()
                    try:
                        vm.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        vm.kill()
                        vm.wait()

if __name__ == "__main__":
    unittest.main()
