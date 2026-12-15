
import pandas as pd
from nicegui import ui, run
import plotly.express as px

from air_app.views.history_viewmodel import HistoryViewModel


def history_page():

    vm = HistoryViewModel()

    @ui.refreshable
    def vis_graf():

        if vm.state.error_message:
            ui.label(
                f"Fejl: {vm.state.error_message}"
            ).classes("text-red-600")

        elif vm.state.data.empty:
            ui.label("Der er ingen historiske data at vise.")

        else:
            parameter = vm.state.parameter

            if parameter == "CO2":
                column = "carbon_dioxide"
                title = "Historisk CO2"
                unit = "CO2 (ppm)"

            elif parameter == "AQI":
                column = "european_aqi"
                title = "Historisk AQI"
                unit = "European AQI"

            else:
                column = "nitrogen_dioxide"
                title = "Historisk NO2"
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
                "Historikken kan ikke vises på grund af en fejl."
            )

        elif vm.state.data.empty:
            ui.label("Der er ingen data i tabellen.")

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

    async def update_history():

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

    ui.label("Historisk luftkvalitet").classes(
        "text-2xl font-bold"
    )

    ui.label(
        "Undersøg luftkvaliteten i en valgt periode."
    )

    spinner = ui.spinner(size="lg")
    spinner.bind_visibility_from(
        vm.state, "is_loading"
    )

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
    ).bind_value(vm.state, "city")

    days_input = ui.number(
        label="Antal dage tilbage",
        value=7,
        min=1,
        max=92,
        step=1
    )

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
        "Hent historiske data",
        on_click=lambda: load_history()
    )

    async def load_history():
        days = days_input.value

        if days is None or not 1 <= days <= 92:
            ui.notify(
                "Vælg et antal dage mellem 1 og 92.",
                type="negative"
            )
            return

        vm.state.past_days = int(days)
        await update_history()

    vis_graf()
    vis_tabel()

    ui.timer(0.1, update_history, once=True)
