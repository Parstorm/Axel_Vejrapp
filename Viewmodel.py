
from nicegui import ui

from Model import make_co2_table,STATIONS
from View import make_co2_plot

def update_plot():

    print("Aktuel state:", vm.state, flush=True)

    # Hent den valgte parameter
    parameter = vm.state["parameter"]

    # Lav grafen ud fra state
    figur = make_co2_plot(
        vm.data,
        parameter
    )

    # Opdater grafen
    plot1.figure = figur
    plot1.update()

    ui.notify("Graf opdateret")


class ViewModel:

    def __init__(self):

        self.data = None

        self.state = {
            "city": "COPENHAGEN",
            "parameter": "CO2"
        }

    def load_data(self):

        self.data = make_co2_table()

        return self.data


vm = ViewModel()

df = vm.load_data()

ui.label("CO2 Forecast App").classes(
    "text-2xl font-bold"
)

ui.label("Data er hentet fra Model.py")



city_select = ui.select(
    options={
        "COPENHAGEN": "København",
        "AARHUS": "Aarhus",
        "LONDON": "London",
        "PARIS": "Paris",
        "ROME": "Rom",
        "MADRID": "Madrid"
    },
    value=vm.state["city"],
    label="Vælg by"
)

city_select.bind_value(vm.state, "city")

parameter_select = ui.select(
    options={
        "CO2": "CO₂",
        "AQI": "AQI",
        "NO2": "NO₂"
    },
    value=vm.state["parameter"],
    label="Vælg parameter"
)

parameter_select.bind_value(vm.state, "parameter")

parameter_select.on_value_change(
    lambda e: print(vm.state, flush=True)
)

city_select.on_value_change(
    lambda e: update_plot()
)

parameter_select.on_value_change(
    lambda e: update_plot()
)

# Viser grafen fra View.py
plot1 = ui.plotly(
    make_co2_plot(df)
).classes("w-full")

ui.run()