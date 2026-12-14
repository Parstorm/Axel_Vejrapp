print("VIEW STARTER")
import pandas as pd
from nicegui import ui, run
import plotly.express as px

from air_app.models.model import STATIONS
from air_app.views.viewmodel import ViewModel


# Opretter ViewModel
def forecast_page():

    vm = ViewModel()

    print("VIEWMODEL OPRETTET")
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


    @ui.refreshable
    def vis_tabel():

        if vm.state.error_message:
            ui.label(
                "Tabellen kan ikke vises på grund af en fejl."
            )

        elif vm.state.data.empty:
            ui.label("Der er ingen data at vise i tabellen.")

        else:
            df = vm.state.data.copy()

            df["time"] = df["time"].dt.strftime(
                "%d-%m-%Y %H:%M"
            )

            ui.table(
                columns=[
                    {
                        "name": "time",
                        "label": "Tidspunkt",
                        "field": "time"
                    },
                    {
                        "name": "carbon_dioxide",
                        "label": "CO2",
                        "field": "carbon_dioxide"
                    },
                    {
                        "name": "european_aqi",
                        "label": "AQI",
                        "field": "european_aqi"
                    },
                    {
                        "name": "nitrogen_dioxide",
                        "label": "NO2",
                        "field": "nitrogen_dioxide"
                    },
                ],
                rows=df.to_dict("records")
            ).classes("w-full")


    async def update_city():

        vm.state.is_loading = True
        vm.state.data = pd.DataFrame()
        vm.state.error_message = None

        vis_graf.refresh()
        vis_tabel.refresh()

        try:
            await run.io_bound(vm.load_data)

        finally:
            vm.state.is_loading = False

            vis_graf.refresh()
            vis_tabel.refresh()


    def update_parameter():
        vis_graf.refresh()
        vis_tabel.refresh()


    print("FØR OVERSKRIFT")

    ui.label("Air Quality Forecast").classes("text-2xl font-bold")

    print("EFTER OVERSKRIFT")


    # Spinner
    spinner = ui.spinner(size="lg")
    spinner.bind_visibility_from(vm.state, "is_loading")

    print("FØR BYVÆLGER")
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

    city_select.bind_value(vm.state, "city")
    city_select.on_value_change(lambda e: update_city())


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

    parameter_select.bind_value(vm.state, "parameter")
    parameter_select.on_value_change(lambda e: update_parameter())


    print("FØR GRAF OG TABEL")

    vis_graf()
    vis_tabel()

    print("EFTER GRAF OG TABEL")

    # Hent startdata, efter siden er blevet vist
    ui.timer(0.1, update_city, once=True)