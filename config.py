import os
import json
import sys

BG_COLOR = "#000000"
BG_SECONDARY = "#0A0A0A"
BG_CARD = "#111111"
BG_HOVER = "#1A1A1A"
BG_INPUT = "#0D0D0D"
ACCENT = "#FF3333"
ACCENT_HOVER = "#FF5555"
ACCENT_DARK = "#CC2929"
TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#AAAAAA"
TEXT_MUTED = "#666666"
BORDER_COLOR = "#FF3333"
BORDER_SUBTLE = "#222222"
SUCCESS_COLOR = "#33FF77"
WARNING_COLOR = "#FFAA33"

FONT_FAMILY = "Segoe UI"
FONT_SIZE_TITLE = 22
FONT_SIZE_HEADING = 16
FONT_SIZE_BODY = 13
FONT_SIZE_SMALL = 11
FONT_SIZE_TINY = 9

WINDOW_WIDTH = 1360
WINDOW_HEIGHT = 760
SEARCH_PANEL_WIDTH = 260
RESULTS_PANEL_WIDTH = 550
DETAIL_PANEL_WIDTH = 550
POSTER_THUMB_WIDTH = 100
POSTER_THUMB_HEIGHT = 150
POSTER_DETAIL_WIDTH = 260
POSTER_DETAIL_HEIGHT = 390

TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/"
TMDB_POSTER_SIZES = ["w92", "w185", "w342", "w500", "w780", "original"]
TMDB_BACKDROP_SIZES = ["w300", "w780", "w1280", "original"]
TMDB_PROFILE_SIZES = ["w45", "w185", "h632", "original"]
TMDB_LOGO_SIZES = ["w45", "w92", "w154", "w185", "w300", "w500", "original"]

def get_app_data_dir() -> str:
    local_app_data = os.getenv('LOCALAPPDATA')
    if not local_app_data:
        local_app_data = os.path.expanduser('~')
    
    path = os.path.join(local_app_data, "Tutankhamal DEV", "Content Info Search Engine")
    if not os.path.exists(path):
        try:
            os.makedirs(path, exist_ok=True)
        except Exception:
            return os.path.dirname(os.path.abspath(__file__))
    return path

DATA_DIR = get_app_data_dir()

if getattr(sys, 'frozen', False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(DATA_DIR, "settings.json")
DEFAULT_OUTPUT_DIR = os.path.join(DATA_DIR, "output")

PROJECT_NAME = "CISE — Content Info Search Engine"
PROJECT_URL = "https://tutankhamal.com"
PROJECT_REPO = "https://github.com/Tutankhamal-DEV/CISE---Tutankhamal-s-Content-Info-Search-Engine"
PROJECT_AUTHOR = "Tutankhamal DEV"
PROJECT_LICENSE = "Modified MIT License"

def get_media_types(lang_code):
    return {
        get_ui_text(lang_code, "all"): "multi",
        get_ui_text(lang_code, "movie"): "movie",
        get_ui_text(lang_code, "tv"): "tv",
    }

LANGUAGES = {
    "Português (BR)": "pt-BR",
    "English": "en-US",
    "Español": "es-ES",
    "Français": "fr-FR",
    "Deutsch": "de-DE",
    "Italiano": "it-IT",
    "日本語": "ja-JP",
}

def get_default_language() -> str:
    import locale
    try:
        lang_code = locale.getdefaultlocale()[0]
        if lang_code:
            if lang_code.startswith("pt"): return "pt-BR"
            if lang_code.startswith("en"): return "en-US"
            if lang_code.startswith("es"): return "es-ES"
            if lang_code.startswith("fr"): return "fr-FR"
            if lang_code.startswith("de"): return "de-DE"
            if lang_code.startswith("it"): return "it-IT"
            if lang_code.startswith("ja"): return "ja-JP"
    except:
        pass
    return "pt-BR"

KEYRING_SERVICE = "TutankhamalSearchEngine"
KEYRING_KEY_API = "tmdb_api_key"
KEYRING_KEY_TOKEN = "tmdb_read_token"

from translations import get_text

def get_ui_text(lang_code: str, key: str, **kwargs) -> str:
    return get_text(lang_code, key, **kwargs)

def _get_credential(key: str) -> str:
    try:
        import keyring
        val = keyring.get_password(KEYRING_SERVICE, key)
        return val or ""
    except Exception:
        return ""

def _set_credential(key: str, value: str):
    try:
        import keyring
        if value:
            keyring.set_password(KEYRING_SERVICE, key, value)
        else:
            try:
                keyring.delete_password(KEYRING_SERVICE, key)
            except keyring.errors.PasswordDeleteError:
                pass
    except Exception as e:
        print(f"[Keyring] Warning: could not store credential: {e}")

def get_icon_path() -> str:
    import sys
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    
    icon_path = os.path.join(base_path, "assets", "icon.ico")
    if os.path.exists(icon_path):
        return icon_path
        
    parent = os.path.dirname(base_path)
    icon_path = os.path.join(parent, "assets", "icon.ico")
    if os.path.exists(icon_path):
        return icon_path
        
    return ""

class Settings:
    _secure_keys = {"tmdb_api_key", "tmdb_read_token"}
    _keyring_map = {
        "tmdb_api_key": KEYRING_KEY_API,
        "tmdb_read_token": KEYRING_KEY_TOKEN,
    }

    _defaults = {
        "tmdb_api_key": "",
        "tmdb_read_token": "",
        "output_dir": DEFAULT_OUTPUT_DIR,
        "language": get_default_language(),
        "export_posters": True,
        "export_backdrops": True,
        "export_cast_photos": True,
        "export_logos": True,
        "export_imdb_data": True,
        "max_cast_photos": 20,
        "max_posters": 5,
        "max_backdrops": 10,
    }

    def __init__(self):
        self._data = dict(self._defaults)
        self.load()

    def load(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                    for sk in self._secure_keys:
                        if sk in saved and saved[sk]:
                            _set_credential(self._keyring_map[sk], saved[sk])
                            del saved[sk]
                    self._data.update(saved)
            except (json.JSONDecodeError, IOError):
                pass

        for sk, kr_key in self._keyring_map.items():
            val = _get_credential(kr_key)
            if val:
                self._data[sk] = val

    def save(self):
        for sk, kr_key in self._keyring_map.items():
            _set_credential(kr_key, str(self._data.get(sk, "")))

        safe_data = {k: v for k, v in self._data.items() if k not in self._secure_keys}
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(safe_data, f, indent=2, ensure_ascii=False)
        except IOError:
            pass

    def get(self, key: str):
        return self._data.get(key, self._defaults.get(key))

    def set(self, key: str, value):
        self._data[key] = value

    def __getattr__(self, name: str):
        if name.startswith("_"):
            return super().__getattribute__(name)
        if name in self._data:
            return self._data[name]
        raise AttributeError(f"Setting '{name}' not found")
