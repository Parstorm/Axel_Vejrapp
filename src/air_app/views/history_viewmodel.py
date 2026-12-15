
from dataclasses import dataclass, field

import pandas as pd

from air_app.models.services import fetch_air_quality


@dataclass
class HistoryState:
    city: str = "COPENHAGEN"
    parameter: str = "CO2"
    past_days: int = 7
    data: pd.DataFrame = field(default_factory=pd.DataFrame)
    error_message: str | None = None
    is_loading: bool = False


class HistoryViewModel:

    def __init__(self):
        self.state = HistoryState()

    def load_data(self):
        self.state.data = pd.DataFrame()
        self.state.error_message = None

        try:
            self.state.data = fetch_air_quality(
                city=self.state.city,
                past_days=self.state.past_days
            )

            if self.state.data.empty:
                self.state.error_message = (
                    "Der blev ikke fundet historiske data."
                )

        except Exception as error:
            self.state.data = pd.DataFrame()
            self.state.error_message = str(error)

        return self.state.data
