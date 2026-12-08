#Imports--

import pandas as pd
import requests
from options import STATIONS



#Laver en funktion der henter koordinater --
#Inddrager stringet "address", og vi forventer at få en tuple med to floats i som vores output
def fetch_coordinates(address) -> tuple[float, float]:

    #Definerer URL
    url = "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=55.6759&longitude=12.5655&hourly=carbon_dioxide,nitrogen_dioxide,european_aqi"

    #Vi definerer her hvad det helt præcist er vi vil have ud af vores API

    params = {
        "name": STATIONS["COPENHAGEN"],
        "count": 1,
        "language": "en",
        "format": "json",
        "countryCode": "DK",
    }

    #Appen skal prøve at hente dataet

    try:
        response = requests.get(
            url,
            params=params,

            #Linjen herunder gør bare at appen skal timeoout efter 5 sec ved langsom loading -
            #Og skal timeout efter 10 sec hvis den er connected, men stopper med at sende noget
            timeout=(5, 10),
        )
        response.raise_for_status()

    #Definerer nogle except betingelser

    except requests.Timeout as error:
        raise RuntimeError("The coordinate request timed out.") from error

    except requests.ConnectionError as error:
        raise RuntimeError("Could not connect to the geocoding service.") from error

    except requests.HTTPError as error:
        raise RuntimeError(
            f"Geocoding returned HTTP {response.status_code}."
        ) from error

#det næste linje gør JSON data til python læselig data (en dictionary), dvs at websitets data bliver konverteret.
    data = response.json()

    # Ud fra det data henter vi "results". Hvis websitet ikke kan finde results, og keyet derfor er tom,
    #Bliver listen tom
    results = data.get("results", [])
    print(results)

#Hvis listen er tom så raise en fejl.
    if not results:
        raise ValueError(f"No coordinates were found for {STATIONS["COPENHAGEN"]}.")

#"Location" er defineret som det første der kommer ud efter location bliver fundet
    location = results[0]

    print(results)


    return (
        float(location["lat"]),
        float(location["lon"]),
    )


def fetch_forecast(
    address: str,
    parameter: str,
    forecast_days: int,
    STATIONS: dict,
):
    #Lat og lon er varibler her som samles af fetch_coordinater
    #lat, lon = fetch_coordinates(address=STATIONS[address])
    lat, lon = STATIONS[address]
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": [parameter, "carbon_dioxide", "european_aqi", "nitrogen_dioxide"],
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
        ],
        "forecast_days": forecast_days,
        "timezone": "Europe/Copenhagen",
        "models": "dmi_seamless",
    }
    print("waiting for response", flush=True)

    response = requests.get(
        url,
        params=params,
        timeout=10,
    )
    response.raise_for_status()
    print("Response received", flush=True)
    data = response.json()
    # Each item in data["hourly"] is a list, so it becomes a column in the DataFrame.
    hourly_dataframe = pd.DataFrame(data["hourly"])
    hourly_dataframe = hourly_dataframe.rename(columns={"time": "date"})
    hourly_dataframe["date"] = pd.to_datetime(hourly_dataframe["date"])

    daily_dataframe = pd.DataFrame(data["daily"])
    daily_dataframe = daily_dataframe.rename(columns={"time": "date"})
    daily_dataframe["date"] = pd.to_datetime(daily_dataframe["date"])

    return hourly_dataframe, daily_dataframe


if __name__ == "__main__":
    print(fetch_forecast(address="COPENHAGEN",
                         parameter="temperature_2m_max",
                         forecast_days=3,
                         STATIONS=STATIONS))

    #print(fetch_forecast("Copenhagen", "temperature_2m", 3))