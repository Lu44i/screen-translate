import json
import os

SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {
    "last_language": "english",
    "tesseract_path": r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    "theme": "System",
    "hotkey": "ctrl+shift+e"
}

class ConfigManager:
    def __init__(self):
        self.settings = DEFAULT_SETTINGS.copy()
        self.load_settings()

    def load_settings(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r") as f:
                    data = json.load(f)
                    self.settings.update(data)
            except Exception as e:
                print(f"Error loading settings: {e}")

    def save_settings(self):
        try:
            with open(SETTINGS_FILE, "w") as f:
                json.dump(self.settings, f, indent=4)
        except Exception as e:
            print(f"Error saving settings: {e}")

    def get(self, key):
        return self.settings.get(key, DEFAULT_SETTINGS.get(key))

    def set(self, key, value):
        self.settings[key] = value
        self.save_settings()

config = ConfigManager()
