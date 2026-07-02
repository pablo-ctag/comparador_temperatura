import os
from typing import List
import typer
from src.openweather_client import OpenWeatherClient
from src.cache import SimpleCache
from dotenv import load_dotenv

# Cargar variables de entorno desde .env si existe
load_dotenv()

app = typer.Typer()


@app.command()
def main(cache_ttl: int = typer.Option(300, "--cache-ttl", help="TTL cache en segundos")):
    """Pide 3 ciudades de forma interactiva y muestra cuál es la más calurosa."""
    cities = []
    while len(cities) < 3:
        city = input(f"Introduce la ciudad {len(cities)+1}: ").strip()
        if not city:
            print("La ciudad no puede estar vacía. Inténtalo de nuevo.")
            continue
        if city.lower() in {c.lower() for c in cities}:
            print("Esa ciudad ya ha sido introducida. Elige otra distinta.")
            continue
        cities.append(city)

    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        typer.echo("ERROR: variable de entorno OPENWEATHER_API_KEY no encontrada.")
        raise typer.Exit(code=2)

    cache = SimpleCache(ttl_seconds=cache_ttl)
    client = OpenWeatherClient(api_key=api_key, cache=cache)
    results = []

    for city in cities[:3]:
        attempts = 0
        while attempts < 3:
            data = client.get_weather_by_city(city)
            if data is None:
                attempts += 1
                if attempts >=3:
                    typer.echo(f"ERROR: No se pudo obtener datos para '{city}' tras {attempts} intentos.")
                    raise typer.Exit(code=3)
                typer.echo(f"Ciudad '{city}' no encontrada o error. Intentando de nuevo ({attempts}/3)...")
                continue
            results.append((city, data))
            break

    # construir y mostrar tabla
    cols = ["Ciudad", "Temperatura (°C)", "Sensación (°C)", "Humedad (%)"]
    # determinar anchos
    rows = []
    for city, datos in results:
        temp = datos.get("temp")
        feels = datos.get("feels_like", temp)
        hum = datos.get("humidity")
        rows.append([city, f"{temp}", f"{feels}", f"{hum}"])

    col_widths = [max(len(str(r[i])) for r in ([cols] + rows)) + 2 for i in range(len(cols))]

    # encabezado
    header = "".join(col.ljust(col_widths[i]) for i, col in enumerate(cols))
    separator = "".join("-" * col_widths[i] for i in range(len(cols)))
    typer.echo(header)
    typer.echo(separator)
    for r in rows:
        typer.echo("".join(str(r[i]).ljust(col_widths[i]) for i in range(len(r))))

    # determinar mayor feels_like y mostrar mensaje
    best = max(results, key=lambda x: x[1].get("feels_like", x[1].get("temp")))
    ciudad, datos = best
    temp_best = datos.get("feels_like", datos.get("temp"))
    humedad_best = datos.get("humidity")
    typer.echo("")
    typer.secho(f"La ciudad más calurosa es {ciudad}: {temp_best} °C, humedad {humedad_best}%", fg=typer.colors.YELLOW)


if __name__ == "__main__":
    app()
