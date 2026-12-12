import pandas as pd
import plotly.express as px
from nicegui import ui


def make_co2_plot(df: pd.DataFrame, parameter: str = "CO2"):

    if parameter == "CO2":

        y_column = "carbon_dioxide (ppm)"
        title = "CO2 Forecast"
        y_label = "CO2 (ppm)"

    elif parameter == "AQI":

        y_column = "european_aqi"
        title = "AQI Forecast"
        y_label = "European AQI"

    elif parameter == "NO2":

        y_column = "nitrogen_dioxide"
        title = "NO2 Forecast"
        y_label = "NO2"

    return px.line(
        df,
        x="time",
        y=y_column,
        markers=True,
        title=title,
        labels={y_column: y_label}
    )