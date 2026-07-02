from src.openweather_client import OpenWeatherClient


def test_client_init():
    client = OpenWeatherClient(api_key="fake")
    assert client.api_key == "fake"
