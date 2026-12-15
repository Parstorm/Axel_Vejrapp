
import pandas as pd
from nicegui import ui, run
import plotly.express as px

from air_app.views.compare_viewmodel import CompareViewModel


def compare_page():

    vm = CompareViewModel()

    @ui.refreshable
    def vis_graf():

        if vm.state.error_message:
            ui.label(
                f"Fejl: {vm.state.error_message}"
            ).classes("text-red-600")

        elif vm.state.data.empty:
            ui.label("Der er ingen data at sammenligne, endnu.")

        else:
            parameter = vm.state.parameter

            if parameter == "CO2":
                column = "carbon_dioxide"
                title = "Sammenligning af CO2"
                unit = "CO2 (ppm)"

            elif parameter == "AQI":
                column = "european_aqi"
                title = "Sammenligning af AQI"
                unit = "European AQI"

            else:
                column = "nitrogen_dioxide"
                title = "Sammenligning af NO2"
                unit = "NO2"

            figure = px.line(
                vm.state.data,
                x="time",
                y=column,
                color="city",
                markers=True,
                title=title,
                labels={
                    column: unit,
                    "city": "By",
                    "time": "Tidspunkt"
                }
            )

            ui.plotly(figure).classes("w-full")

    async def update_comparison():

        vm.state.is_loading = True
        vm.state.data = pd.DataFrame()
        vm.state.error_message = None

        vis_graf.refresh()

        try:
            await run.io_bound(vm.load_data)

        finally:
            vm.state.is_loading = False
            vis_graf.refresh()

    def update_parameter():
        vis_graf.refresh()

    ui.label("Sammenlign byer").classes(
        "text-2xl font-bold"
    )

    ui.label(
        "Sammenlign luftkvaliteten i to forskellige byer."
    )

    spinner = ui.spinner(size="lg")
    spinner.bind_visibility_from(
        vm.state, "is_loading"
    )

    city_options = {
        "COPENHAGEN": "København",
        "AARHUS": "Aarhus",
        "LONDON": "London",
        "PARIS": "Paris",
        "ROME": "Rom",
        "MADRID": "Madrid"
    }

    city1_select = ui.select(
        options=city_options,
        value=vm.state.city1,
        label="Første by"
    ).bind_value(vm.state, "city1")

    city2_select = ui.select(
        options=city_options,
        value=vm.state.city2,
        label="Anden by"
    ).bind_value(vm.state, "city2")

    parameter_select = ui.select(
        options={
            "CO2": "CO₂",
            "AQI": "AQI",
            "NO2": "NO₂"
        },
        value=vm.state.parameter,
        label="Vælg parameter"
    ).bind_value(vm.state, "parameter")

    parameter_select.on_value_change(
        lambda e: update_parameter()
    )

    ui.button(
        "Sammenlign byer",
        on_click=update_comparison
    )

    vis_graf()

    ui.timer(0.1, update_comparison, once=True)
