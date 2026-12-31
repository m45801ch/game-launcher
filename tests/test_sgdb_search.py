import unittest
from unittest.mock import patch

from game_launcher import AddGameWindow


class FakeVar:
    def __init__(self, value=""):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = value


class FakeWindow:
    def __init__(self, sgdb="", name_en="", name_zh=""):
        self.sgdb_search_var = FakeVar(sgdb)
        self.name_en_var = FakeVar(name_en)
        self.name_zh_var = FakeVar(name_zh)


class SgdbSearchTests(unittest.TestCase):
    def test_empty_input_uses_english_name_and_fills_input(self):
        window = FakeWindow(
            sgdb="",
            name_en="Shining Force II",
            name_zh="光明與黑暗續戰篇II 古代的封印",
        )

        with patch("game_launcher.open_external_url") as mock_open:
            AddGameWindow.open_sgdb(window)

        self.assertEqual(window.sgdb_search_var.get(), "Shining Force II")
        mock_open.assert_called_once_with(
            "https://www.steamgriddb.com/search/grids?term=Shining%20Force%20II"
        )

    def test_whitespace_only_input_uses_english_name_and_fills_input(self):
        window = FakeWindow(sgdb="   ", name_en="Hades", name_zh="黑帝斯")

        with patch("game_launcher.open_external_url") as mock_open:
            AddGameWindow.open_sgdb(window)

        self.assertEqual(window.sgdb_search_var.get(), "Hades")
        mock_open.assert_called_once_with(
            "https://www.steamgriddb.com/search/grids?term=Hades"
        )

    def test_existing_input_is_preserved(self):
        window = FakeWindow(
            sgdb="Dragon Quest VII", name_en="Different Name", name_zh="其他名稱"
        )

        with patch("game_launcher.open_external_url") as mock_open:
            AddGameWindow.open_sgdb(window)

        self.assertEqual(window.sgdb_search_var.get(), "Dragon Quest VII")
        mock_open.assert_called_once_with(
            "https://www.steamgriddb.com/search/grids?term=Dragon%20Quest%20VII"
        )

    def test_falls_back_to_chinese_name_when_english_name_empty(self):
        window = FakeWindow(sgdb="", name_en="", name_zh="黑帝斯")

        with patch("game_launcher.open_external_url") as mock_open:
            AddGameWindow.open_sgdb(window)

        mock_open.assert_called_once_with(
            "https://www.steamgriddb.com/search/grids?term=%E9%BB%91%E5%B8%9D%E6%96%AF"
        )

    def test_warns_when_all_names_are_empty(self):
        window = FakeWindow(sgdb="", name_en="", name_zh="")

        with patch("game_launcher.open_external_url") as mock_open, patch(
            "game_launcher.messagebox.showwarning"
        ) as mock_warning:
            AddGameWindow.open_sgdb(window)

        mock_open.assert_not_called()
        mock_warning.assert_called_once()


if __name__ == "__main__":
    unittest.main()
