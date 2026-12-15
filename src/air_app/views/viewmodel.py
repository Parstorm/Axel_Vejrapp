from dataclasses import dataclass, field
import pandas as pd

from air_app.models.services import fetch_air_quality
from air_app.models.repository import UserPreferencesRepository


@dataclass
class State:
    city: str = "COPENHAGEN"
    parameter: str = "CO2"
    data: pd.DataFrame = field(default_factory=pd.DataFrame)
    error_message: str | None = None
    is_loading: bool = False


class ViewModel:

    def __init__(self):
        self.repository = UserPreferencesRepository()
        self.state = State()

        self.state.city = self.repository.get_last_city()
        self.state.parameter = self.repository.get_last_parameter()

    def load_data(self):
        self.state.data = pd.DataFrame()
        self.state.error_message = None

        try:
            self.state.data = fetch_air_quality(
                city=self.state.city,
                forecast_days=3
            )

            if self.state.data.empty:
                self.state.error_message = (
                    "Der blev ikke fundet data for den valgte by."
                )

        except Exception as error:
            self.state.data = pd.DataFrame()
            self.state.error_message = str(error)

        return self.state.data

    def save_city(self) -> None:
        self.repository.save_last_city(self.state.city)

    def save_parameter(self) -> None:
        self.repository.save_last_parameter(self.state.parameter)

    def get_favorites(self) -> list[str]:
        return self.repository.get_favorites()

    def add_favorite(self) -> None:
        self.repository.add_favorite(self.state.city)

    def remove_favorite(self, city: str) -> None:
        self.repository.remove_favorite(city)