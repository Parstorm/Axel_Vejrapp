import pandas as pd
import requests

lat=0
lon=0
name=None

STATIONS={
    "COPENHAGEN": (55.6759,12.5655),
    "AARHUS": (56.1567,10.2108),
    "LONDON": (51.5085,-0.1257),
    "PARIS": (48.8534,2.3488),
    "ROME": (41.8919,12.5113),
    "MADRID": (40.4165,-3.7026),
}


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
        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        # Kontrollerer om API'et returnerer en HTTP-fejl
        response.raise_for_status()

        data = response.json()

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "Forbindelsen til API'et fik timeout."
        )

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Kunne ikke oprette forbindelse til API'et. "
            "Kontroller din internetforbindelse."
        )

    except requests.exceptions.HTTPError:
        raise RuntimeError(
            f"API'et returnerede en HTTP-fejl: {response.status_code}"
        )

    # Kontrollerer om API'et faktisk har returneret data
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


#Vi forventer at der kommer en pandas dataframe ud af denne funktion
def make_co2_table() -> pd.DataFrame:

#Funktionen skal returnere en dataframe (den lever derfor op til vores førnævnte forventning)
    return pd.DataFrame(

#Dictionary laves:
        {

#I det skal tid registrers
            "time": ["08:00", "10:00", "12:00", "14:00", "16:00"],

#Der skal så også registreres den tilhørende carbon dioxide på tidspunktet
            "carbon_dioxide (ppm)": [421.2, 422.5, 424.1, 423.6, 422.8],

            "european_aqi": [37, 41, 45, 43, 38],

            #Trin 3 nyt linje af vores hardkoded data
            "nitrogen_dioxide": [12.1, 13.4, 14.2, 13.8, 12.9]

        }

    )



if __name__ == "__main__":
    print(fetch_air_quality(address="COPENHAGEN",
                         parameter="temperature_2m_max",
                         forecast_days=3,
                         STATIONS=STATIONS))

    #print(fetch_forecast("Copenhagen", "temperature_2m", 3))





















    #TING SOM JEG MÅSKE SKAL BRUGE SENERE:

    # Laver en funktion der henter koordinater --
    # Inddrager stringet "address", og vi forventer at få en tuple med to floats i som vores output
    """def fetch_coordinates(address) -> tuple[float, float]:

        #Definerer URL
        url = "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=55.6759&longitude=12.5655&hourly=carbon_dioxide,nitrogen_dioxide,european_aqi"

        #Vi definerer her hvad det helt præcist er vi vil have ud af vores API

        params = {
            "name": STATIONS["Copenhagen"],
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
        )"""

