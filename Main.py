import pandas as pd
from nicegui import ui
import plotly.express as px
import requests

#Vi "laver" dataet:

#Vi forventer at der kommer en pandas dataframe ud af denne funktion
def make_co2_table() -> pd.DataFrame:

#Funktionen skal returnere en dataframe (den lever derfor op til vores førnævnte forventning)
    return pd.DataFrame(

#Dictionary laves:
        {

#I det skal tid registrers
            "time": ["08:00", "10:00", "12:00", "14:00", "16:00"],

#Der skal så også registreres den tilhørende carbon dioxide på tidspunktet
            "carbon_dioxide (ppm)": [421.2, 422.5, 424.1, 423.6, 422.8],

            "european_aqi": [37, 41, 45, 43, 38]

        }

    )


def make_co2_plot(df: pd.DataFrame, parameter: str ="CO2"):

    if parameter=="CO2":
        y_column="carbon_dioxide (ppm)"
        title="CO2 Forecast"
        y_label="CO2 (ppm)"

    else:
        y_column="european_aqi"
        title="AQI Forecast"
        y_label="European AQI"


    return px.line(
        df,
        x="time",
        y=y_column,
        markers=True,
        title=title,
        labels={y_column:y_label}
    )


def update_plot(parameter: str):

    figur=make_co2_plot(make_co2_table(), parameter)

    plot1.figure=figur
    plot1.update()

    ui.notify("forecast updated")

ui.label("CO2 Forecast App").classes("text-2xl font-bold")
ui.label("Model data for copenhagen")
with ui.card():
    ui.label("knapper, der ændrer vist data")
    ui.button("CO2", on_click=lambda: update_plot("CO2"))
    ui.button("AQI", on_click=lambda: update_plot("AQI"))



plot1=ui.plotly(make_co2_plot(make_co2_table())).classes("w-full")

ui.run()