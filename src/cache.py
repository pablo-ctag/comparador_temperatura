import json
import time
from pathlib import Path

CACHE_DIR = Path(".cache")
CACHE_DIR.mkdir(exist_ok=True)

class SimpleCache:
    def __init__(self, ttl_seconds: int = 300):
        self.ttl = ttl_seconds
        self.path = CACHE_DIR / "weather_cache.json"
        if not self.path.exists():
            self._write({})

    def _read(self):
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f)

    def get(self, key):
        data = self._read()
        item = data.get(key)
        if not item:
            return None
        if time.time() - item["ts"] > self.ttl:
            return None
        return item["value"]

    def set(self, key, value):
        data = self._read()
        data[key] = {"ts": time.time(), "value": value}
        self._write(data)
