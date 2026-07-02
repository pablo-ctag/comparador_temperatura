import json
import types
import requests

from src.openweather_client import OpenWeatherClient
from src.cache import SimpleCache


class DummyResp:
    def __init__(self, status_code, json_data=None):
        self.status_code = status_code
        self._json = json_data or {}

    def json(self):
        return self._json

    def raise_for_status(self):
        raise requests.HTTPError(f"HTTP {self.status_code}")


def test_fetch_success(monkeypatch, tmp_path):
    # Mock requests.get to return a valid payload
    def fake_get(url, params, timeout):
        payload = {"main": {"temp": 20.0, "feels_like": 21.0, "humidity": 50}}
        return DummyResp(200, payload)

    monkeypatch.setattr("requests.get", fake_get)
    client = OpenWeatherClient(api_key="x")
    res = client.get_weather_by_city("Madrid")
    assert res["temp"] == 20.0
    assert res["feels_like"] == 21.0
    assert res["humidity"] == 50


def test_fetch_not_found(monkeypatch):
    def fake_get(url, params, timeout):
        return DummyResp(404)

    monkeypatch.setattr("requests.get", fake_get)
    client = OpenWeatherClient(api_key="x")
    res = client.get_weather_by_city("NoSuchCity")
    assert res is None


def test_cache_integration(monkeypatch, tmp_path):
    # Ensure that cached value is used and _fetch not called twice
    calls = {"count": 0}

    def fake_get(url, params, timeout):
        calls["count"] += 1
        payload = {"main": {"temp": 10.0, "feels_like": 11.0, "humidity": 40}}
        return DummyResp(200, payload)

    monkeypatch.setattr("requests.get", fake_get)
    cache = SimpleCache(ttl_seconds=60)
    client = OpenWeatherClient(api_key="x", cache=cache)

    r1 = client.get_weather_by_city("Lisbon")
    r2 = client.get_weather_by_city("Lisbon")
    assert calls["count"] == 1
    assert r1 == r2
