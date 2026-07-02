import os
import builtins
from io import StringIO
import pytest

from src import cli


def test_cli_interactive(monkeypatch, tmp_path, capsys):
    # Prepare .env with fake key
    monkeypatch.setenv('OPENWEATHER_API_KEY', 'fake')

    # Mock OpenWeatherClient.get_weather_by_city to return predictable data
    class Dummy:
        def __init__(self, *a, **k):
            pass
        def get_weather_by_city(self, city):
            mapping = {
                'A': {'temp': 10, 'feels_like': 11, 'humidity': 50},
                'B': {'temp': 20, 'feels_like': 21, 'humidity': 40},
                'C': {'temp': 15, 'feels_like': 16, 'humidity': 30},
            }
            return mapping.get(city)

    monkeypatch.setattr('src.cli.OpenWeatherClient', Dummy)

    # Simulate user input for 3 cities
    inputs = iter(['A', 'B', 'C'])
    monkeypatch.setattr('builtins.input', lambda prompt='': next(inputs))

    # Run CLI main
    runner = cli.app
    # typer.run would call sys.exit; call function directly
    cli.main()

    captured = capsys.readouterr()
    assert 'Ciudad' in captured.out
    assert 'La ciudad más calurosa es B' in captured.out
