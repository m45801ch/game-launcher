import html
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from game_launcher import GameLauncherApp


class FakeResponse:
    def __init__(self, text="", json_data=None):
        self.text = text
        self._json = json_data or {}

    def json(self):
        return self._json


def search_row(appid, title):
    safe_title = html.escape(title)
    return (
        f'<a class="search_result_row" '
        f'href="https://store.steampowered.com/app/{appid}/game/?snr=1_7_7_151_150_1">'
        f'<span class="title">{safe_title}</span></a>'
    )


def search_page(*rows):
    return f"<html><body>{''.join(rows)}</body></html>"


def store_page(name, image_url, description="測試簡介"):
    return (
        f'<html><body>'
        f'<div class="apphub_AppName">{html.escape(name)}</div>'
        f'<div class="game_description_snippet">{html.escape(description)}</div>'
        f'<img class="game_header_image_full" src="{html.escape(image_url)}">'
        f'</body></html>'
    )


class FakeSteam:
    def __init__(self, search_pages, stores):
        self.search_pages = search_pages
        self.stores = stores
        self.requests = []

    def get(self, url, headers=None, cookies=None, timeout=None):
        self.requests.append(url)
        parsed = urlparse(url)
        if "/search/" in parsed.path:
            params = parse_qs(parsed.query)
            term = params.get("term", [""])[0]
            lang = params.get("l", [""])[0]
            return FakeResponse(self.search_pages.get((term, lang), "<html></html>"))
        if "/app/" in parsed.path:
            appid = parsed.path.split("/app/")[1].split("/")[0]
            return FakeResponse(self.stores.get(appid, "<html></html>"))
        if "appdetails" in parsed.path:
            appid = parse_qs(parsed.query).get("appids", [""])[0]
            return FakeResponse(
                json_data={appid: {"success": True, "data": {"movies": []}}}
            )
        return FakeResponse("<html></html>")


def lookup(query, steam):
    with patch("game_launcher.requests.get", side_effect=steam.get):
        return GameLauncherApp.fetch_game_info_from_steam(object(), query)


class SteamLookupTests(unittest.TestCase):
    def test_rejects_fuzzy_results_when_no_title_matches(self):
        steam = FakeSteam(
            search_pages={
                ("Shining Force II", "english"): search_page(
                    search_row(1239080, "Door Kickers 2: Task Force North")
                ),
                ("Shining Force II", "tchinese"): search_page(
                    search_row(2370170, "地球再次變四方！？ 數位方塊地球防衛軍2")
                ),
            },
            stores={
                "1239080": store_page(
                    "Door Kickers 2", "https://cdn.example.com/kickers.jpg?t=1"
                ),
                "2370170": store_page(
                    "地球再次變四方！？ 數位方塊地球防衛軍2",
                    "https://cdn.example.com/edf.jpg?t=1",
                ),
            },
        )

        self.assertIsNone(lookup("Shining Force II", steam))

    def test_selects_exact_match_after_unrelated_first_result(self):
        query = "STAR WARS Jedi Knight: Dark Forces II"
        steam = FakeSteam(
            search_pages={
                (query, "english"): search_page(
                    search_row(2370170, "EARTH DEFENSE FORCE: WORLD BROTHERS 2"),
                    search_row(32380, "STAR WARS™ Jedi Knight: Dark Forces II"),
                ),
            },
            stores={
                "32380": store_page(
                    "STAR WARS™ Jedi Knight: Dark Forces II",
                    "https://cdn.example.com/dark_forces.jpg?t=1",
                ),
            },
        )

        result = lookup(query, steam)

        self.assertIsNotNone(result)
        self.assertIn("/app/32380/", result["steam_url"])
        self.assertEqual(
            result["image_url"], "https://cdn.example.com/dark_forces.jpg?t=1"
        )

    def test_accepts_exact_traditional_chinese_title(self):
        query = "雙人成行"
        steam = FakeSteam(
            search_pages={
                (query, "tchinese"): search_page(
                    search_row(999, "雙人成行 2"),
                    search_row(1426210, "雙人成行"),
                ),
            },
            stores={
                "999": store_page(
                    "雙人成行 2", "https://cdn.example.com/wrong.jpg?t=1"
                ),
                "1426210": store_page(
                    "雙人成行", "https://cdn.example.com/it_takes_two.jpg?t=1"
                ),
            },
        )

        result = lookup(query, steam)

        self.assertIsNotNone(result)
        self.assertIn("/app/1426210/", result["steam_url"])
        self.assertEqual(
            result["image_url"], "https://cdn.example.com/it_takes_two.jpg?t=1"
        )

    def test_url_encodes_query_with_ampersand(self):
        query = "Dead & Buried"
        steam = FakeSteam(
            search_pages={
                (query, "english"): search_page(
                    search_row(555, "Dead & Buried")
                ),
            },
            stores={
                "555": store_page(
                    "Dead & Buried", "https://cdn.example.com/dead_buried.jpg?t=1"
                ),
            },
        )

        result = lookup(query, steam)

        self.assertIsNotNone(result)
        self.assertIn("/app/555/", result["steam_url"])

    def test_rejects_infestation_result_for_cheat_engine(self):
        steam = FakeSteam(
            search_pages={
                ("Cheat Engine", "english"): search_page(
                    search_row(555570, "Infestation: The New Z")
                ),
            },
            stores={
                "555570": store_page(
                    "Infestation: The New Z",
                    "https://cdn.example.com/infestation.jpg?t=1",
                ),
            },
        )

        self.assertIsNone(lookup("Cheat Engine", steam))


if __name__ == "__main__":
    unittest.main()
