"""Synthetic model contract, not ASUS hardware or QEMU SCI evidence."""
import unittest
from emulator.ec_gpe_model import Controller

class ControllerTests(unittest.TestCase):
    def test_enabled_event_dispatches_once(self):
        ec = Controller()
        ec.enable()
        ec.inject(0x18)
        self.assertTrue(ec.sci)
        self.assertEqual(ec.service(), [0x80])
        self.assertFalse(ec.sci)
        self.assertEqual(ec.service(), [])

    def test_disabled_gpe_retains_pending_event(self):
        ec = Controller()
        ec.inject(0x18)
        self.assertFalse(ec.sci)
        self.assertEqual(ec.service(), [])
        ec.enable()
        self.assertTrue(ec.sci)
        self.assertEqual(ec.service(), [0x80])

    def test_unrelated_event_does_not_notify_power_button(self):
        ec = Controller()
        ec.enable()
        ec.inject(0x19)
        self.assertTrue(ec.sci)
        self.assertEqual(ec.service(), [])
        self.assertFalse(ec.sci)

    def test_multiple_events_consumed_without_duplicates(self):
        ec = Controller()
        ec.enable()
        for event in (0x18, 0x19, 0x18):
            ec.inject(event)
        self.assertEqual(ec.service(), [0x80, 0x80])
        self.assertEqual(ec.service(), [])
