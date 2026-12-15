
import pandas as pd
import requests

from air_app.models.model import STATIONS

AIR_QUALITY_URL = (
    "https://air-quality-api.open-meteo.com/v1/air-quality"
)

def fetch_air_quality(
    city: str,
    forecast_days: int = 3,
    past_days: int | None = None
) -> pd.DataFrame:

    if city not in STATIONS:
        raise ValueError(f"Byen '{city}' findes ikke.")

    if past_days is not None and not 0 <= past_days <= 92:
        raise ValueError("past_days skal være mellem 0 og 92.")

    if past_days is None and not 0 <= forecast_days <= 7:
        raise ValueError("forecast_days skal være mellem 0 og 7.")

    lat, lon = STATIONS[city]

    url = AIR_QUALITY_URL

    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": [
            "carbon_dioxide",
            "european_aqi",
            "nitrogen_dioxide",
        ],
        "timezone": "auto",
    }

    if past_days is not None:
        params["past_days"] = past_days
        params["forecast_days"] = 0
    else:
        params["forecast_days"] = forecast_days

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


def fetch_current_air_quality_all_cities() -> pd.DataFrame:

    cities = list(STATIONS.keys())

    latitudes = [
        STATIONS[city][0] for city in cities
    ]

    longitudes = [
        STATIONS[city][1] for city in cities
    ]

    params = {
        "latitude": ",".join(map(str, latitudes)),
        "longitude": ",".join(map(str, longitudes)),
        "current": [
            "european_aqi",
            "nitrogen_dioxide"
        ],
    }

    try:
        response = requests.get(
            AIR_QUALITY_URL,
            params=params,
            timeout=15
        )
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "Forbindelsen til API'et fik timeout."
        )

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Kunne ikke oprette forbindelse til API'et."
        )

    except requests.exceptions.HTTPError:
        raise RuntimeError(
            f"API'et returnerede en HTTP-fejl: "
            f"{response.status_code}"
        )

    if not isinstance(data, list):
        raise ValueError(
            "API'et returnerede ikke data for flere byer."
        )

    rows = []

    for city, result in zip(cities, data):

        current = result.get("current", {})

        if not current:
            continue

        rows.append({
            "city": city,
            "latitude": STATIONS[city][0],
            "longitude": STATIONS[city][1],
            "time": current.get("time"),
            "european_aqi": current.get("european_aqi"),
            "nitrogen_dioxide": current.get(
                "nitrogen_dioxide"
            )
        })

    df = pd.DataFrame(rows)

    if df.empty:
        raise ValueError(
            "Der blev ikke fundet aktuelle luftkvalitetsdata."
        )

    return df
