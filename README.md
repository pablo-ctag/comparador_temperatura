# Comparador de Temperatura - Fase 1

Proyecto CLI para comparar la temperatura (`feels_like`) entre tres ciudades usando OpenWeather API.

Requisitos:

- Python 3.10+
- Crear variable de entorno `OPENWEATHER_API_KEY` con tu API key.

También puedes crear un fichero `.env` en la raíz del proyecto con el contenido:

```
OPENWEATHER_API_KEY=TU_API_KEY_AQUI
```
El programa cargará automáticamente `.env` si existe.

Instalación:

```bash
pip install -r requirements.txt
```

Uso:

```bash
python -m src.cli
```

Para ejecutar desde la terminal integrada de VS Code (PowerShell):

```powershell
# crea .env (PowerShell)
"OPENWEATHER_API_KEY=TU_API_KEY_AQUI" | Out-File -Encoding UTF8 .env

# instalar dependencias
pip install -r requirements.txt

# ejecutar CLI
python -m src.cli
```

En `cmd.exe`:

```cmd
echo OPENWEATHER_API_KEY=TU_API_KEY_AQUI > .env
pip install -r requirements.txt
python -m src.cli
```

Tests:

```bash
pytest
```
