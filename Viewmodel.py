# viewmodel.py

from dataclasses import dataclass, field
import pandas as pd

from Model import fetch_air_quality


@dataclass
class State:

    city: str = "COPENHAGEN"

    parameter: str = "CO2"

    data: pd.DataFrame = field(
        default_factory=pd.DataFrame
    )


class ViewModel:

    def __init__(self):

        self.state = State()

    def load_data(self):

        self.state.data = fetch_air_quality(
            city=self.state.city,
            forecast_days=3
        )

        return self.state.data