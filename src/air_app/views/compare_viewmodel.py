
from dataclasses import dataclass, field

import pandas as pd

from air_app.models.services import fetch_air_quality


@dataclass
class CompareState:
    city1: str = "COPENHAGEN"
    city2: str = "AARHUS"
    parameter: str = "CO2"
    data: pd.DataFrame = field(default_factory=pd.DataFrame)
    error_message: str | None = None
    is_loading: bool = False


class CompareViewModel:

    def __init__(self):
        self.state = CompareState()

    def load_data(self):

        self.state.data = pd.DataFrame()
        self.state.error_message = None

        try:
            if self.state.city1 == self.state.city2:
                raise ValueError(
                    "Vælg to forskellige byer."
                )

            df1 = fetch_air_quality(
                city=self.state.city1,
                forecast_days=3
            )

            df2 = fetch_air_quality(
                city=self.state.city2,
                forecast_days=3
            )

            df1 = df1.copy()
            df2 = df2.copy()

            df1["city"] = self.state.city1
            df2["city"] = self.state.city2

            self.state.data = pd.concat(
                [df1, df2],
                ignore_index=True
            )

            if self.state.data.empty:
                self.state.error_message = (
                    "Der blev ikke fundet data."
                )

        except Exception as error:
            self.state.data = pd.DataFrame()
            self.state.error_message = str(error)

        return self.state.data
