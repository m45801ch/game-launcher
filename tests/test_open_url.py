import unittest
from unittest.mock import patch

from game_launcher import open_external_url


class OpenExternalUrlTests(unittest.TestCase):
    def test_uses_default_browser_when_available(self):
        with patch("game_launcher.webbrowser.open", return_value=True) as mock_open, patch(
            "game_launcher.os.startfile", create=True
        ) as mock_startfile, patch("game_launcher.subprocess.Popen") as mock_popen:
            self.assertTrue(open_external_url("https://example.com"))

        mock_open.assert_called_once_with("https://example.com")
        mock_startfile.assert_not_called()
        mock_popen.assert_not_called()

    def test_falls_back_to_installed_browser_when_default_fails(self):
        chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        url = "https://store.steampowered.com/app/555570/"

        with patch("game_launcher.webbrowser.open", return_value=False), patch(
            "game_launcher.os.startfile", side_effect=OSError("no association"), create=True
        ), patch(
            "game_launcher.get_browser_candidates", return_value=[chrome]
        ), patch("game_launcher.os.path.isfile", side_effect=lambda p: p == chrome), patch(
            "game_launcher.subprocess.Popen"
        ) as mock_popen:
            self.assertTrue(open_external_url(url))

        mock_popen.assert_called_once_with([chrome, url], close_fds=True)

    def test_returns_false_when_no_method_works(self):
        url = "https://example.com"
        with patch("game_launcher.webbrowser.open", return_value=False), patch(
            "game_launcher.os.startfile", side_effect=OSError("no association"), create=True
        ), patch(
            "game_launcher.get_browser_candidates", return_value=[]
        ), patch(
            "game_launcher.subprocess.Popen", side_effect=OSError("blocked")
        ):
            self.assertFalse(open_external_url(url))


if __name__ == "__main__":
    unittest.main()
