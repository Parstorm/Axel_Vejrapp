import pandas as pd
from nicegui import ui
import plotly.express as px

from Model import STATIONS
from Viewmodel import ViewModel

def update_plot():

    # Hent data for den valgte by
    vm.load_data()

    # Find den valgte parameter
    parameter = vm.state.parameter

    # Vælg kolonne, titel og enhed
    if parameter == "CO2":

        column = "carbon_dioxide"
        title = "CO2 Forecast"
        unit = "CO2 (ppm)"

    elif parameter == "AQI":

        column = "european_aqi"
        title = "AQI Forecast"
        unit = "European AQI"

    elif parameter == "NO2":

        column = "nitrogen_dioxide"
        title = "NO2 Forecast"
        unit = "NO2"

    # Lav grafen
    figure = px.line(
        vm.state.data,
        x="time",
        y=column,
        markers=True,
        title=title,
        labels={
            column: unit
        }
    )

    # Opdater grafen
    plot1.figure = figure
    plot1.update()

    print(vm.state.city, vm.state.parameter)



# Opretter ViewModel
vm = ViewModel()

# Henter data
vm.load_data()


# Overskrift
ui.label("Air Quality Forecast").classes(
    "text-2xl font-bold"
)

# Byvælger
city_select = ui.select(
    options={
        "COPENHAGEN": "København",
        "AARHUS": "Aarhus",
        "LONDON": "London",
        "PARIS": "Paris",
        "ROME": "Rom",
        "MADRID": "Madrid"
    },
    value=vm.state.city,
    label="Vælg by"
)

# Binder byvælger til state
city_select.bind_value(vm.state, "city")


# Parameter-vælger
parameter_select = ui.select(
    options={
        "CO2": "CO₂",
        "AQI": "AQI",
        "NO2": "NO₂"
    },
    value=vm.state.parameter,
    label="Vælg parameter"
)

# Binder parameter til state
parameter_select.bind_value(vm.state, "parameter")

city_select.on_value_change(
    lambda e: update_plot()
)

parameter_select.on_value_change(
    lambda e: update_plot()
)


# Graf
plot1 = ui.plotly(
    px.line(
        vm.state.data,
        x="time",
        y="carbon_dioxide",
        title="CO2 Forecast",
        labels={
            "carbon_dioxide": "CO2 (ppm)"
        }
    )
).classes("w-full")


ui.run()
