print("VIEW STARTER")
import pandas as pd
from nicegui import ui, run
import plotly.express as px

from air_app.models.model import STATIONS
from air_app.views.viewmodel import ViewModel
from nicegui.storage import Storage
import nicegui

# Opretter ViewModel
def forecast_page():
    print("NiceGUI version:", nicegui.__version__)
    print("Storage secret registreret:", Storage.secret is not None)

    vm = ViewModel()

    print("VIEWMODEL OPRETTET")
    @ui.refreshable
    def vis_graf():

        if vm.state.error_message:
            ui.label(
                f"Fejl: {vm.state.error_message}"
            ).classes("text-red-600")

        elif vm.state.data.empty:
            ui.label("Der er ingen data at vise, loader nok bare.")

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
                "Tabellen kan ikke vises på grund af en fejl, jeg er ikke helt sikker på hvad det er for en dog."
            )

        elif vm.state.data.empty:
            ui.label("Der er ingen data at vise i tabellen lig nu, vent evt. lidt.")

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


    ui.label("Air Quality Forecast").classes("text-2xl font-bold")


    # Spinner
    spinner = ui.spinner(size="lg")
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

    async def change_city(e):
        vm.state.city = e.value
        vm.save_city()
        await update_city()

    city_select.on_value_change(change_city)

    city_select.bind_value(vm.state, "city")

    async def choose_favorite(city):
        vm.state.city = city
        city_select.value = city
        vm.save_city()
        await update_city()

    def add_current_favorite():
        vm.add_favorite()
        show_favorites.refresh()

    def remove_current_favorite(city):
        vm.remove_favorite(city)
        show_favorites.refresh()

    @ui.refreshable
    def show_favorites():
        favorites = vm.get_favorites()

        ui.label("Dine favoritbyer").classes("text-lg font-bold")

        if not favorites:
            ui.label("Du har endnu ingen favoritbyer.")
            return

        for city in favorites:
            with ui.row().classes("items-center"):
                ui.button(
                    city,
                    on_click=lambda c=city: choose_favorite(c)
                )
                ui.button(
                    "Fjern",
                    on_click=lambda c=city: remove_current_favorite(c)
                ).props("flat color=negative")

    ui.button(
        "Gem valgt by som favorit",
        on_click=add_current_favorite
    )

    show_favorites()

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

    def change_parameter(e):
        vm.state.parameter = e.value
        vm.save_parameter()
        update_parameter()

    parameter_select.on_value_change(change_parameter)

    parameter_select.bind_value(vm.state, "parameter")


    vis_graf()
    vis_tabel()

    # Hent startdata, efter siden er blevet vist
    ui.timer(0.1, update_city, once=True)