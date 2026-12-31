import subprocess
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
        profile = r"C:\Users\GIGI\AppData\Local\game_launcher_browser"

        with patch.dict(
            "game_launcher.os.environ",
            {"LOCALAPPDATA": r"C:\Users\GIGI\AppData\Local"},
            clear=True,
        ), patch("game_launcher.get_browser_candidates", return_value=[chrome]), patch(
            "game_launcher.os.path.isfile", side_effect=lambda p: p == chrome
        ), patch("game_launcher.subprocess.Popen") as mock_popen, patch(
            "game_launcher.webbrowser.open", return_value=True
        ) as mock_open, patch(
            "game_launcher.os.startfile", create=True
        ) as mock_startfile:
            mock_popen.return_value.wait.side_effect = subprocess.TimeoutExpired("chrome", 0.8)
            self.assertTrue(open_external_url(url))

        mock_popen.assert_called_once_with(
            [
                chrome,
                f"--user-data-dir={profile}",
                "--no-first-run",
                "--no-default-browser-check",
                "--new-window",
                url,
            ],
            close_fds=True,
        )
        mock_open.assert_not_called()
        mock_startfile.assert_not_called()

    def test_uses_firefox_new_window_flag(self):
        firefox = r"C:\Program Files\Mozilla Firefox\firefox.exe"
        url = "https://example.com"

        with patch("game_launcher.get_browser_candidates", return_value=[firefox]), patch(
            "game_launcher.os.path.isfile", return_value=True
        ), patch("game_launcher.subprocess.Popen") as mock_popen:
            mock_popen.return_value.wait.side_effect = subprocess.TimeoutExpired("firefox", 0.8)
            self.assertTrue(open_external_url(url))

        mock_popen.assert_called_once_with([firefox, "-new-window", url], close_fds=True)

    def test_falls_back_to_wscript_shell_when_browser_exits_with_error(self):
        chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        url = "https://store.steampowered.com/app/555570/"
        proc = unittest.mock.MagicMock()
        proc.wait.return_value = 4294930433

        with patch("game_launcher.get_browser_candidates", return_value=[chrome]), patch(
            "game_launcher.os.path.isfile", return_value=True
        ), patch("game_launcher.subprocess.Popen", return_value=proc), patch(
            "game_launcher.subprocess.run"
        ) as mock_run, patch("game_launcher.webbrowser.open") as mock_open:
            mock_run.return_value = subprocess.CompletedProcess([], 0)
            self.assertTrue(open_external_url(url))

        mock_open.assert_not_called()
        mock_run.assert_called_once()
        args, kwargs = mock_run.call_args
        self.assertEqual(args[0][0], "powershell.exe")
        self.assertIn("WScript.Shell", args[0][-1])
        self.assertEqual(kwargs["env"]["GAME_LAUNCHER_URL"], url)

    def test_wscript_timeout_is_treated_as_launched(self):
        chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        url = "https://example.com"
        proc = unittest.mock.MagicMock()
        proc.wait.return_value = 4294930433

        with patch("game_launcher.get_browser_candidates", return_value=[chrome]), patch(
            "game_launcher.os.path.isfile", return_value=True
        ), patch("game_launcher.subprocess.Popen", return_value=proc), patch(
            "game_launcher.subprocess.run", side_effect=subprocess.TimeoutExpired([], 1.5)
        ), patch("game_launcher.webbrowser.open") as mock_open:
            self.assertTrue(open_external_url(url))

        mock_open.assert_not_called()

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
        ) as mock_startfile, patch("game_launcher.subprocess.Popen") as mock_popen, patch(
            "game_launcher.subprocess.run", return_value=subprocess.CompletedProcess([], 1)
        ):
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
        ) as mock_startfile, patch("game_launcher.subprocess.Popen") as mock_popen, patch(
            "game_launcher.subprocess.run", return_value=subprocess.CompletedProcess([], 1)
        ):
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
        ) as mock_startfile, patch(
            "game_launcher.subprocess.run", return_value=subprocess.CompletedProcess([], 1)
        ):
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
        ), patch(
            "game_launcher.subprocess.run", return_value=subprocess.CompletedProcess([], 1)
        ):
            self.assertFalse(open_external_url(url))


if __name__ == "__main__":
    unittest.main()
