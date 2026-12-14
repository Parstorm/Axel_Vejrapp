from nicegui import ui

from air_app.views.view import forecast_page


def header():
    with ui.header():
        ui.label("Air Quality App").classes("text-xl font-bold")

        ui.space()

        ui.link("Forecast", "/forecast").classes("text-white")
        ui.link("Historik", "/history").classes("text-white")


@ui.page("/")
def root():
    header()
    ui.label("Velkommen til Air Quality App").classes("text-2xl")


@ui.page("/forecast")
def forecast():
    header()
    forecast_page()


if __name__ in {"__main__", "__mp_main__"}:
    ui.run()