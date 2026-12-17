import pathlib
import re
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT / "emulator/acpi/power-button.asl"

class DispatchTest(unittest.TestCase):
    def evaluate(self, source, event):
        with tempfile.TemporaryDirectory() as directory:
            asl = pathlib.Path(directory) / "model.asl"
            asl.write_text(source)
            aml = asl.with_suffix(".aml")
            subprocess.run(["iasl", "-p", str(aml.with_suffix("")), str(asl)], check=True, timeout=30)
            result = subprocess.run(["acpiexec", "-b", f"execute TEST {event}", str(aml)], capture_output=True, text=True, check=True, timeout=30)
            output = result.stdout + result.stderr
            print(output)
            values = re.findall(r"(?i)\[Integer\]\s*=\s*([0-9a-f]+)\b", output)
            self.assertEqual(len(values), 1, "Expected exactly one integer result")
            notifications = re.findall(r"Received a Device Notify on \[PWRB\].*?Value 0x80\b", output)
            return int(values[0], 16), len(notifications)

    def test_dispatch(self):
        source = SOURCE.read_text()
        for event, expected in [("0x18", 1), ("0x19", 0)]:
            with self.subTest(event=event):
                self.assertEqual(self.evaluate(source, event), (expected, expected))

    def test_mutated_mapping_is_detected(self):
        source = SOURCE.read_text()
        self.assertEqual(source.count("Arg0 == 0x18"), 1)
        mutated = source.replace("Arg0 == 0x18", "Arg0 == 0x19")
        observed = self.evaluate(mutated, "0x18")
        self.assertEqual(observed, (0, 0))
        with self.assertRaises(AssertionError):
            self.assertEqual(observed, (1, 1))

if __name__ == "__main__":
    unittest.main()
