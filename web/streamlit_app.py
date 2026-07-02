import os
import sys
import streamlit as st
import pandas as pd
import altair as alt

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.openweather_client import OpenWeatherClient
from src.cache import SimpleCache

st.set_page_config(page_title="Comparador de Temperatura", layout="wide")

st.title("Comparador de Temperatura")

MIN_CITIES = 2
MAX_CITIES = 10
CITY_OPTIONS = [
    "Madrid",
    "Barcelona",
    "Sevilla",
    "Valencia",
    "Bilbao",
    "Lisboa",
    "Paris",
    "Berlin",
    "Roma",
]

if "city_options" not in st.session_state:
    st.session_state.city_options = list(CITY_OPTIONS)

with st.sidebar:
    st.header("Opciones")
    st.caption("Elige ciudades de la lista o añádelas nuevas")
    selected_cities = st.multiselect(
        "Ciudades",
        options=st.session_state.city_options,
        default=[],
        key="selected_cities",
        help=f"Puedes seleccionar entre {MIN_CITIES} y {MAX_CITIES} ciudades.",
    )

    new_city = st.text_input(
        "Añadir ciudad nueva",
        placeholder="Ej. Málaga",
        help="Escribe una ciudad y pulsa el botón para añadirla al listado.",
    )
    if st.button("Añadir ciudad"):
        city_name = new_city.strip()
        if city_name:
            if city_name not in st.session_state.city_options:
                st.session_state.city_options.append(city_name)
                st.success(f"Se añadió '{city_name}' al listado.")
            else:
                st.info(f"'{city_name}' ya estaba en el listado.")
        else:
            st.warning("Escribe el nombre de una ciudad antes de añadirla.")

    units = st.selectbox("Unidades", options=["metric", "imperial"], index=0)
    cache_ttl = st.number_input("Cache TTL (segundos)", min_value=0, value=300)

st.write("Selecciona ciudades desde la barra lateral o añádelas manualmente para comparar su clima.")

if st.button("Comparar"):
    if not MIN_CITIES <= len(selected_cities) <= MAX_CITIES:
        st.error(f"Selecciona entre {MIN_CITIES} y {MAX_CITIES} ciudades.")
    else:
        api_key = os.getenv("OPENWEATHER_API_KEY")
        if not api_key:
            st.error("OPENWEATHER_API_KEY no encontrada. Crea un .env con la clave y recarga.")
        else:
            cache = SimpleCache(ttl_seconds=cache_ttl)
            client = OpenWeatherClient(api_key=api_key, units=units, cache=cache)
            results = []
            for city in selected_cities:
                data = client.get_weather_by_city(city)
                if data is None:
                    st.warning(f"No se encontraron datos para: {city}")
                    continue
                results.append({
                    "Ciudad": city,
                    "Temperatura": data.get("temp"),
                    "Sensación": data.get("feels_like", data.get("temp")),
                    "Humedad (%)": data.get("humidity"),
                    "Condición": data.get("condition", "Desconocido"),
                    "Icono": data.get("icon", "🌤️"),
                })

            if results:
                df = pd.DataFrame(results)
                df["Temperatura"] = pd.to_numeric(df["Temperatura"], errors="coerce")
                df["Sensación"] = pd.to_numeric(df["Sensación"], errors="coerce")
                df["Humedad (%)"] = pd.to_numeric(df["Humedad (%)"], errors="coerce")

                units_label = "°C" if units == "metric" else "°F"
                hottest = df.loc[df["Sensación"].idxmax()]
                st.success(f"La ciudad más calurosa es {hottest['Ciudad']}: {hottest['Sensación']} {units_label}")

                st.write("### Resultados")
                cols = st.columns(2)
                for i, row in enumerate(df.to_dict("records")):
                    card_col = cols[i % 2]
                    border = "3px solid #ff4b4b" if row["Ciudad"] == hottest["Ciudad"] else "1px solid #e5e7eb"
                    with card_col:
                        st.markdown(
                            f"""
                            <div style="border:{border}; border-radius:12px; padding:16px; margin-bottom:12px; background:#111827; color:#f9fafb; box-shadow:0 4px 12px rgba(0,0,0,0.25);">
                                <h4 style="margin:0 0 8px 0;">{row['Icono']} {row['Ciudad']}</h4>
                                <div style="font-size:0.75rem; color:#9ca3af; text-transform:uppercase; letter-spacing:0.08em;">Temperatura</div>
                                <div style="font-size:1.15rem; font-weight:700; color:#fbbf24; margin-bottom:6px;">{row['Temperatura']} {units_label}</div>
                                <div style="font-size:0.75rem; color:#9ca3af; text-transform:uppercase; letter-spacing:0.08em;">Sensación</div>
                                <div style="font-size:1.15rem; font-weight:700; color:#f59e0b; margin-bottom:6px;">{row['Sensación']} {units_label}</div>
                                <div style="font-size:0.75rem; color:#9ca3af; text-transform:uppercase; letter-spacing:0.08em;">Humedad</div>
                                <div style="font-size:1.15rem; font-weight:700; color:#38bdf8; margin-bottom:6px;">{row['Humedad (%)']} %</div>
                                <div style="font-size:0.8rem; color:#d1d5db;">{row['Condición']}</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                st.write("### Gráfico comparativo")
                colors = ["#ef4444" if city == hottest["Ciudad"] else "#2563eb" for city in df["Ciudad"]]
                chart = (
                    alt.Chart(df)
                    .mark_bar()
                    .encode(
                        x=alt.X("Ciudad:N", title="Ciudad"),
                        y=alt.Y("Temperatura:Q", title=f"Temperatura ({units_label})"),
                        color=alt.Color(
                            "Ciudad:N",
                            legend=None,
                            scale=alt.Scale(domain=list(df["Ciudad"]), range=colors),
                        ),
                        tooltip=["Ciudad", "Temperatura"],
                    )
                    .properties(height=320)
                )
                st.altair_chart(chart, use_container_width=True)
            else:
                st.info("No hay resultados a mostrar.")
