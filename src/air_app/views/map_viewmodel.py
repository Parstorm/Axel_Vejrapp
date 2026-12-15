
from dataclasses import dataclass, field

import pandas as pd

from air_app.models.services import (
    fetch_current_air_quality_all_cities
)


@dataclass
class MapState:
    parameter: str = "european_aqi"
    data: pd.DataFrame = field(default_factory=pd.DataFrame)
    error_message: str | None = None
    is_loading: bool = False


class MapViewModel:

    def __init__(self):
        self.state = MapState()

    def load_data(self):

        self.state.data = pd.DataFrame()
        self.state.error_message = None

        try:
            self.state.data = (
                fetch_current_air_quality_all_cities()
            )

            if self.state.data.empty:
                self.state.error_message = (
                    "Der blev ikke fundet data."
                )

        except Exception as error:
            self.state.data = pd.DataFrame()
            self.state.error_message = str(error)

        return self.state.data
