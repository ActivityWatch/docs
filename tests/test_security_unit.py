"""Check the systemd unit readers copy from the security documentation.

Run with: python3 -m unittest discover -s tests
"""

import configparser
from pathlib import Path
import textwrap
import unittest


class SecurityUnitTest(unittest.TestCase):
    def test_firewall_precedes_normal_login_sessions(self):
        source = (Path(__file__).parents[1] / "src/security.rst").read_text()
        section = source.split(".. code-block:: ini\n", 1)[1]
        block = section.split("\n\nOrdering it", 1)[0]
        unit = configparser.ConfigParser(interpolation=None)
        unit.read_string(textwrap.dedent(block))

        # Display-manager ordering alone misses console and SSH logins.
        before = unit["Unit"]["Before"].split()
        self.assertIn("systemd-user-sessions.service", before)
        self.assertIn("display-manager.service", before)
        self.assertEqual(unit["Install"]["WantedBy"], "multi-user.target")
        self.assertTrue(unit["Service"]["ExecStop"].startswith("-/usr/sbin/nft "))


if __name__ == "__main__":
    unittest.main()
