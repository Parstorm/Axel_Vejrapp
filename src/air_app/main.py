from nicegui import ui
from air_app.views.compare import compare_page
from air_app.views.view import forecast_page
from air_app.views.history import history_page
from air_app.views.map import map_page

#Laver en ui page med historik
@ui.page("/history")
def history():
    header()
    history_page()


def header():
    with ui.header():
        #Laver min heading
        ui.label("Luft Kvalitet App, af Axel").classes("text-xl font-bold")

        ui.space()

        ui.link("Forecast", "/forecast").classes("text-white")
        ui.link("Historik", "/history").classes("text-red")
        ui.link("Sammenlign", "/compare").classes("text-yellow")
        ui.link("Europakort", "/map").classes("text-white")


@ui.page("/")
def root():
    header()
    ui.label("Vejrapp (Axel) - 13/12/2026, Rong, Programmering B :). Klik på et af valgmulighederne"
             "i top højre hjørne").classes("text-2xl")


@ui.page("/forecast")
def forecast():
    header()
    forecast_page()

@ui.page("/compare")
def compare():
    header()
    compare_page()

@ui.page("/map")
def map():
    header()
    map_page()

if __name__ in {"__main__", "__mp_main__"}:
    ui.run(
        storage_secret="air_app_lokal_storage_secret_2026",
        port=8080,
        reload=False
    )
