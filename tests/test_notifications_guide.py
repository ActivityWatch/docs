"""Keep the notification guide's instructions scoped to the released v0.14.6 UI.

These check the guide, not notification delivery or native tray behavior.
Run with: python3 -m unittest discover -s tests
"""

from pathlib import Path
import unittest


GUIDE = Path(__file__).resolve().parents[1] / "src" / "notifications.rst"


class NotificationGuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = " ".join(GUIDE.read_text().split())

    def test_release_scope_and_fixed_day_boundary(self):
        self.assertIn("v0.14.6", self.text)
        self.assertIn("04:00 local time", self.text)
        self.assertIn("does not follow", self.text)
        self.assertNotIn("again at the **Start of day** set in **Settings**", self.text)

    def test_no_unreleased_desktop_switch_instructions(self):
        self.assertNotIn("**Desktop notifications** switches", self.text)
        self.assertIn("all four types are on by default", self.text)
        self.assertIn("no switches for individual desktop notification types", self.text)

    def test_saved_enabled_setting_and_tray_toggle_warning(self):
        self.assertIn("Windows and Linux", self.text)
        self.assertIn("can turn notifications off", self.text)
        self.assertIn("use the tray item instead of the switch", self.text)

    def test_numbered_setup_uses_restart_not_saved_switch_then_tray(self):
        setup = self.text.split("1. Open", 1)[1].split(
            "Alerts are checked periodically", 1
        )[0]
        self.assertIn("After saving, restart ActivityWatch", setup)
        self.assertIn("Do not click the tray toggle after saving the switch as on", setup)
        self.assertIn("If you followed the setup steps above, you have already restarted", self.text)

    def test_alert_changes_require_restart(self):
        self.assertIn("After changing alerts", self.text)
        self.assertIn("restart the notification module", self.text)

    def test_no_unreleased_running_status_instructions(self):
        self.assertIn("v0.14.6 has no running-status indicator", self.text)
        self.assertNotIn("* **Running:**", self.text)
        self.assertNotIn("**Not reported in the last 30 seconds:**", self.text)
        self.assertNotIn("**Not reported to this server yet:**", self.text)
