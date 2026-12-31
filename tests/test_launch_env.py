import os
import unittest
from unittest.mock import patch

from game_launcher import is_restricted_launch


class LaunchEnvTests(unittest.TestCase):
    def test_detects_dsh_restricted_launch(self):
        with patch.dict(
            os.environ, {"DSH_SESSION_ID": "session-test"}, clear=True
        ):
            self.assertTrue(is_restricted_launch())

    def test_normal_launch_is_not_restricted(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(is_restricted_launch())


if __name__ == "__main__":
    unittest.main()
