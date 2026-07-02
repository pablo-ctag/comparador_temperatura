import requests
from tenacity import retry, stop_after_attempt, wait_fixed
from typing import Optional

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


class OpenWeatherClient:
    def __init__(self, api_key: str, units: str = "metric", lang: str = "es", cache=None):
        self.api_key = api_key
        self.units = units
        self.lang = lang
        self.cache = cache

    def _build_cache_key(self, city_name: str) -> str:
        return f"weather:{self.units}:{city_name.lower()}"

    def _weather_icon(self, condition: str) -> str:
        condition = (condition or "").lower()
        if "clear" in condition:
            return "☀️"
        if "cloud" in condition:
            return "☁️"
        if "rain" in condition or "drizzle" in condition:
            return "🌧️"
        if "thunder" in condition:
            return "⛈️"
        if "snow" in condition:
            return "❄️"
        if "mist" in condition or "fog" in condition or "haze" in condition:
            return "🌫️"
        return "🌤️"

    @retry(stop=stop_after_attempt(3), wait=wait_fixed(1))
    def _fetch(self, city_name: str) -> Optional[dict]:
        params = {
            "q": city_name,
            "appid": self.api_key,
            "units": self.units,
            "lang": self.lang
        }
        resp = requests.get(BASE_URL, params=params, timeout=10)
        if resp.status_code == 200:
            j = resp.json()
            main = j.get("main", {})
            weather = (j.get("weather") or [{}])[0]
            condition = weather.get("main", "Desconocido")
            description = weather.get("description", "")
            return {
                "temp": main.get("temp"),
                "feels_like": main.get("feels_like"),
                "humidity": main.get("humidity"),
                "condition": condition,
                "description": description,
                "icon": self._weather_icon(condition),
            }
        elif resp.status_code == 404:
            return None
        else:
            resp.raise_for_status()

    def get_weather_by_city(self, city_name: str) -> Optional[dict]:
        key = self._build_cache_key(city_name)
        if self.cache:
            cached = self.cache.get(key)
            if cached is not None:
                return cached

        result = self._fetch(city_name)
        if result is not None and self.cache:
            self.cache.set(key, result)
        return result
