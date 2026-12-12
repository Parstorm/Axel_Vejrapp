import pandas as pd
from nicegui import ui, run
import plotly.express as px

from Model import STATIONS
from Viewmodel import ViewModel

@ui.refreshable
def vis_graf():
    if vm.state.error_message:
        ui.label(
            f"Fejl: {vm.state.error_message}"
        ).classes("text-red-600")

    elif vm.state.data.empty:
        ui.label("Der er ingen data at vise.")

    else:
        parameter = vm.state.parameter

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

        figure = px.line(
            vm.state.data,
            x="time",
            y=column,
            markers=True,
            title=title,
            labels={column: unit}
        )

        ui.plotly(figure).classes("w-full")


    print("By:", vm.state.city)
    print(vm.state.city, vm.state.parameter)

async def update_city():
    # Vis at appen henter data
    vm.state.is_loading = True

    # Fjern gamle data og gamle fejlbeskeder
    vm.state.data = pd.DataFrame()
    vm.state.error_message = None

    # Opdater visningerne, så gamle data forsvinder
    vis_graf.refresh()
    vis_tabel.refresh()

    try:
        # Hent data i en separat tråd
        await run.io_bound(vm.load_data)

    finally:
        # Skjul spinneren, når datahentningen er afsluttet
        vm.state.is_loading = False

        # Opdater graf og tabel med de nye data
        vis_graf.refresh()
        vis_tabel.refresh()

# Opretter ViewModel
vm = ViewModel()

# Henter data
vm.load_data()


# Overskrift
ui.label("Air Quality Forecast").classes(
    "text-2xl font-bold"
)

spinner=ui.spinner(size="lg")
spinner.bind_visibility_from(vm.state, "is_loading")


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
    lambda e: update_city()
)

parameter_select.on_value_change(
    lambda e: (vis_graf.refresh(),
               vis_tabel.refresh()
               )
                )


# Graf
vis_graf()

@ui.refreshable
def vis_tabel():
    if vm.state.error_message:
        ui.label("Tabellen kan ikke vises på grund af en fejl.")

    elif vm.state.data.empty:
        ui.label("Der er ingen data at vise i tabellen.")

    else:
        # Lav en kopi, så originaldata ikke ændres
        df = vm.state.data.copy()

        # Formater tidspunktet
        df["time"] = df["time"].dt.strftime("%d-%m-%Y %H:%M")

        ui.table(
            columns=[
                {"name": "time", "label": "Tidspunkt", "field": "time"},
                {"name": "carbon_dioxide", "label": "CO2", "field": "carbon_dioxide"},
                {"name": "european_aqi", "label": "AQI", "field": "european_aqi"},
                {"name": "nitrogen_dioxide", "label": "NO2", "field": "nitrogen_dioxide"},
            ],
            rows=df.to_dict("records")
        ).classes("w-full")

vis_tabel()

ui.run()
