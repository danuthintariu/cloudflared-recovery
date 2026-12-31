import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "cloudflared_recovery"
spec = importlib.util.spec_from_file_location("recovery", ROOT / "recovery.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
advance, status = module.advance, module.status
OPTIONS = dict(interval=10, retry=30, reboot_hours=24, enabled=True, reboot_enabled=True)
T = 100000

class RecoveryTests(unittest.TestCase):
    def tick(self, record, minutes, state="stopped", online=True, options=OPTIONS):
        return advance(record, T + minutes * 60, state, online, options)

    def test_not_immediate_then_retry(self):
        r = {}
        for m in (0, 10, 20):
            r, action = self.tick(r, m)
            self.assertIsNone(action)
        r, action = self.tick(r, 30)
        self.assertEqual(action, "start")
        self.assertEqual(r["starts"], 1)
        for m in (40, 50):
            r, action = self.tick(r, m)
            self.assertIsNone(action)
        r, action = self.tick(r, 60)
        self.assertEqual((action, r["starts"]), ("start", 2))

    def test_offline_resets_eligibility(self):
        r, _ = self.tick({}, 0)
        r, _ = self.tick(r, 10, online=False)
        self.assertEqual(r["online_since"], 0)
        for m in (20, 30, 40):
            r, action = self.tick(r, m)
            self.assertIsNone(action)
        r, action = self.tick(r, 50)
        self.assertEqual(action, "start")
        self.assertTrue(r["offline"])

    def test_unknown_and_disabled(self):
        for online in (False, None):
            r, a = self.tick({}, 0, online=online)
            self.assertIsNone(a)
            self.assertEqual(r["online_since"], 0)
        r, a = self.tick({}, 0, options={**OPTIONS,"enabled":False})
        self.assertEqual(r["online_since"], 0)
        self.assertIsNone(a)

    def test_single_reboot(self):
        r, reboots = {}, 0
        for m in range(0, 3001, 10):
            r, action = self.tick(r, m)
            if action == "reboot":
                reboots += 1
                self.assertEqual(m, 1440)
        self.assertEqual(reboots, 1)
        self.assertEqual(r["reboot"], 1)

    def test_reboot_disabled(self):
        r = {}
        for m in range(0, 1501, 10):
            r, action = self.tick(r, m, options={**OPTIONS,"reboot_enabled":False})
            self.assertNotEqual(action, "reboot")

    def test_gap_resets(self):
        r, _ = self.tick({}, 0)
        r, a = self.tick(r, 1440)
        self.assertIsNone(a)
        self.assertEqual(r["online_since"], T + 1440 * 60)

    def test_recovery(self):
        r, _ = self.tick({}, 0)
        r, a = self.tick(r, 10, state="started")
        self.assertEqual((r,a), ({}, "recovered"))

    def test_recovery_status(self):
        self.assertEqual(status("started", True, {}, None, OPTIONS), "healthy")
        self.assertEqual(status("stopped", None, {}, None, OPTIONS), "waiting_internet")
        self.assertEqual(status("stopped", True, {"reboot":1}, None, OPTIONS), "reboot_limit")

if __name__ == "__main__":
    unittest.main()

