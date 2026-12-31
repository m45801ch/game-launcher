"""應用程式版本資訊（唯一來源）。"""

APP_VERSION = "1.01"
APP_DISPLAY_VERSION = f"v{APP_VERSION}"

# 後續每次修改版號加 0.0.1（第三段 +1；顯示版號由 1.01 → 1.02）
_major, _patch = APP_VERSION.split(".")
APP_VERSION_TUPLE = (int(_major), 0, int(_patch), 0)

PACKAGE_NAME = f"game_launcher_v{APP_VERSION}"
