
import pandas as pd
import requests

from air_app.models.model import STATIONS


def fetch_air_quality(city: str, forecast_days: int = 3) -> pd.DataFrame:

    if city not in STATIONS:
        raise ValueError(f"Byen '{city}' findes ikke.")

    lat, lon = STATIONS[city]

    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": [
            "carbon_dioxide",
            "european_aqi",
            "nitrogen_dioxide",
        ],
        "forecast_days": forecast_days,
        "timezone": "auto",
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        raise RuntimeError("Forbindelsen til API'et fik timeout.")

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Kunne ikke oprette forbindelse til API'et. "
            "Kontroller din internetforbindelse."
        )

    except requests.exceptions.HTTPError:
        raise RuntimeError(
            f"API'et returnerede en HTTP-fejl: {response.status_code}"
        )

    if (
        "hourly" not in data
        or not data["hourly"]
        or not data["hourly"].get("time")
    ):
        raise ValueError(
            f"API'et returnerede ingen luftkvalitetsdata for {city}."
        )

    df = pd.DataFrame(data["hourly"])
    df["time"] = pd.to_datetime(df["time"])

    return df
