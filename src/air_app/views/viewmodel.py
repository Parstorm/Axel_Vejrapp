# viewmodel.py

from dataclasses import dataclass, field
import pandas as pd

from air_app.models.services import fetch_air_quality


@dataclass
class State:

    city: str = "COPENHAGEN"

    parameter: str = "CO2"

    data: pd.DataFrame = field(
        default_factory=pd.DataFrame
    )

    error_message: str | None = None

    is_loading: bool=False


class ViewModel:

    def __init__(self):

        self.state = State()

    def load_data(self):
        # Fjern gamle data, så de ikke vises ved en fejl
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