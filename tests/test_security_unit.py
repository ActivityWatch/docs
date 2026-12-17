"""Check the systemd unit readers copy from the security documentation.

Run with: python3 -m unittest discover -s tests
"""

import configparser
from pathlib import Path
import textwrap
import unittest
from unittest.mock import patch


class SecurityUnitTest(unittest.TestCase):
    def test_firewall_precedes_normal_login_sessions(self):
        source = (Path(__file__).parents[1] / "src/security.rst").read_text()
        section = source.split(".. code-block:: ini\n", 1)[1]
        block_lines = []
        for line in section.lstrip("\n").splitlines():
            if line and not line.startswith("    "):
                break
            block_lines.append(line)
        block = "\n".join(block_lines)
        unit = configparser.ConfigParser(interpolation=None)
        unit.read_string(textwrap.dedent(block))

        # Display-manager ordering alone misses console and SSH logins.
        before = unit["Unit"]["Before"].split()
        self.assertIn("systemd-user-sessions.service", before)
        self.assertIn("display-manager.service", before)
        self.assertEqual(unit["Install"]["WantedBy"], "multi-user.target")
        self.assertTrue(unit["Service"]["ExecStop"].startswith("-/usr/sbin/nft "))

    def test_following_prose_can_be_reworded(self):
        source = (Path(__file__).parents[1] / "src/security.rst").read_text()
        reworded = source.replace("\n\nOrdering it", "\n\nThe ordering above", 1)
        self.assertNotEqual(source, reworded)
        with patch.object(Path, "read_text", return_value=reworded):
            self.test_firewall_precedes_normal_login_sessions()


if __name__ == "__main__":
    unittest.main()
