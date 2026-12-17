import pathlib
import re
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class DispatchTest(unittest.TestCase):
    def test_dispatch(self):
        with tempfile.TemporaryDirectory() as directory:
            aml = pathlib.Path(directory) / "model"
            subprocess.run(["iasl", "-p", str(aml), str(ROOT / "emulator/acpi/power-button.asl")], check=True, timeout=30)
            for event, expected in [("0x18", 1), ("0x19", 0)]:
                with self.subTest(event=event):
                    result = subprocess.run(["acpiexec", "-b", f"execute TEST {event}", str(aml)+".aml"], capture_output=True, text=True, check=True, timeout=30)
                    output = result.stdout + result.stderr
                    print(output)
                    self.assertRegex(output, rf"(?i)\[Integer\]\s*=\s*0*{expected}\b")

if __name__ == "__main__":
    unittest.main()
