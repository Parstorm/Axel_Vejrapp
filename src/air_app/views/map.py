
import pandas as pd
from nicegui import ui, run
import plotly.express as px

from air_app.views.map_viewmodel import MapViewModel


def map_page():

    vm = MapViewModel()

    @ui.refreshable
    def vis_kort():

        if vm.state.error_message:
            ui.label(
                f"Fejl: {vm.state.error_message}"
            ).classes("text-red-600")

        elif vm.state.data.empty:
            ui.label("Der er ingen data at vise på kortet.")

        else:
            parameter = vm.state.parameter

            if parameter == "european_aqi":
                title = "Aktuelt European Air Quality Index"
                label = "European AQI"

            else:
                title = "Aktuel nitrogen dioxide"
                label = "NO2"

            figure = px.scatter_geo(
                vm.state.data,
                lat="latitude",
                lon="longitude",
                color=parameter,
                hover_name="city",
                hover_data={
                    "latitude": False,
                    "longitude": False,
                    "time": True,
                    "european_aqi": True,
                    "nitrogen_dioxide": True
                },
                title=title,
                labels={
                    parameter: label,
                    "time": "Tidspunkt",
                    "city": "By"
                },
                color_continuous_scale="RdYlGn_r",
                scope="europe",
                projection="natural earth"
            )

            ui.plotly(figure).classes("w-full")

    async def update_map():

        vm.state.is_loading = True
        vm.state.data = pd.DataFrame()
        vm.state.error_message = None

        vis_kort.refresh()

        try:
            await run.io_bound(vm.load_data)

        finally:
            vm.state.is_loading = False
            vis_kort.refresh()

    def update_parameter():
        vis_kort.refresh()

    ui.label("Luftkvalitet i Europa").classes(
        "text-2xl font-bold"
    )

    ui.label(
        "Kortet viser aktuelle luftkvalitetsmålinger "
        "for alle byerne i stationslisten."
    )

    spinner = ui.spinner(size="lg")
    spinner.bind_visibility_from(
        vm.state, "is_loading"
    )

    parameter_select = ui.select(
        options={
            "european_aqi": "European AQI",
            "nitrogen_dioxide": "NO2"
        },
        value=vm.state.parameter,
        label="Vælg måling"
    ).bind_value(vm.state, "parameter")

    parameter_select.on_value_change(
        lambda e: update_parameter()
    )

    ui.button(
        "Opdater kort",
        on_click=update_map
    )

    vis_kort()

    ui.timer(0.1, update_map, once=True)
