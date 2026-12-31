import unittest
from unittest.mock import patch

from game_launcher import get_browser_candidates, open_external_url


class OpenExternalUrlTests(unittest.TestCase):
    def setUp(self):
        log_patch = patch("game_launcher._log_browser_attempt")
        self.addCleanup(log_patch.stop)
        log_patch.start()

    def test_prefers_installed_browser_over_default_association(self):
        chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        url = "https://store.steampowered.com/app/555570/"

        with patch("game_launcher.get_browser_candidates", return_value=[chrome]), patch(
            "game_launcher.os.path.isfile", side_effect=lambda p: p == chrome
        ), patch("game_launcher.subprocess.Popen") as mock_popen, patch(
            "game_launcher.webbrowser.open", return_value=True
        ) as mock_open, patch(
            "game_launcher.os.startfile", create=True
        ) as mock_startfile:
            self.assertTrue(open_external_url(url))

        mock_popen.assert_called_once_with([chrome, "--new-window", url], close_fds=True)
        mock_open.assert_not_called()
        mock_startfile.assert_not_called()

    def test_uses_firefox_new_window_flag(self):
        firefox = r"C:\Program Files\Mozilla Firefox\firefox.exe"
        url = "https://example.com"

        with patch("game_launcher.get_browser_candidates", return_value=[firefox]), patch(
            "game_launcher.os.path.isfile", return_value=True
        ), patch("game_launcher.subprocess.Popen") as mock_popen:
            self.assertTrue(open_external_url(url))

        mock_popen.assert_called_once_with([firefox, "-new-window", url], close_fds=True)

    def test_chrome_candidate_precedes_edge_across_program_files_dirs(self):
        env = {
            "PROGRAMFILES(X86)": r"C:\Program Files (x86)",
            "PROGRAMFILES": r"C:\Program Files",
            "LOCALAPPDATA": r"C:\Users\GIGI\AppData\Local",
        }
        with patch.dict("game_launcher.os.environ", env, clear=True):
            candidates = get_browser_candidates()

        chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        self.assertIn(chrome, candidates)
        self.assertIn(edge, candidates)
        self.assertLess(candidates.index(chrome), candidates.index(edge))

    def test_falls_back_to_default_browser_when_no_installed_browser_found(self):
        url = "https://example.com"
        with patch("game_launcher.get_browser_candidates", return_value=[]), patch(
            "game_launcher.webbrowser.open", return_value=True
        ) as mock_open, patch(
            "game_launcher.os.startfile", create=True
        ) as mock_startfile, patch("game_launcher.subprocess.Popen") as mock_popen:
            self.assertTrue(open_external_url(url))

        mock_open.assert_called_once_with(url)
        mock_startfile.assert_not_called()
        mock_popen.assert_not_called()

    def test_falls_back_to_startfile_when_default_browser_returns_false(self):
        url = "https://example.com"
        with patch("game_launcher.get_browser_candidates", return_value=[]), patch(
            "game_launcher.webbrowser.open", return_value=False
        ), patch(
            "game_launcher.os.startfile", create=True
        ) as mock_startfile, patch("game_launcher.subprocess.Popen") as mock_popen:
            self.assertTrue(open_external_url(url))

        mock_startfile.assert_called_once_with(url)
        mock_popen.assert_not_called()

    def test_falls_back_to_startfile_when_browser_launch_fails(self):
        chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        url = "https://example.com"
        with patch("game_launcher.get_browser_candidates", return_value=[chrome]), patch(
            "game_launcher.os.path.isfile", return_value=True
        ), patch(
            "game_launcher.subprocess.Popen", side_effect=OSError("blocked")
        ), patch(
            "game_launcher.webbrowser.open", return_value=False
        ), patch(
            "game_launcher.os.startfile", create=True
        ) as mock_startfile:
            self.assertTrue(open_external_url(url))

        mock_startfile.assert_called_once_with(url)

    def test_returns_false_when_no_method_works(self):
        url = "https://example.com"
        with patch("game_launcher.get_browser_candidates", return_value=[]), patch(
            "game_launcher.webbrowser.open", return_value=False
        ), patch(
            "game_launcher.os.startfile", side_effect=OSError("no association"), create=True
        ), patch(
            "game_launcher.subprocess.Popen", side_effect=OSError("blocked")
        ):
            self.assertFalse(open_external_url(url))


if __name__ == "__main__":
    unittest.main()
