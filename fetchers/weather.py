import requests


# Bangkok coordinates
def get_location() -> dict:
    response = requests.get("https://ipapi.co/json/")
    response.raise_for_status()
    data = response.json()
    return {
        "city": data["city"],
        "latitude": data["latitude"],
        "longitude": data["longitude"],
    }


def fetch_weather() -> dict:
    location = get_location()
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "weather_code",
            "wind_speed_10m",
            "apparent_temperature",
        ],
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_probability_max",
        ],
        "timezone": "Asia/Bangkok",
        "forecast_days": 1,
    }

    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()

    current = data["current"]
    daily = data["daily"]

    return {
        "city": location["city"],
        "temperature": current["temperature_2m"],
        "feels_like": current["apparent_temperature"],
        "humidity": current["relative_humidity_2m"],
        "wind_speed": current["wind_speed_10m"],
        "weather_code": current["weather_code"],
        "temp_max": daily["temperature_2m_max"][0],
        "temp_min": daily["temperature_2m_min"][0],
        "rain_chance": daily["precipitation_probability_max"][0],
        "description": interpret_weather_code(current["weather_code"]),
    }


def interpret_weather_code(code: int) -> str:
    codes = {
        0: "Clear sky ☀️",
        1: "Mainly clear 🌤️",
        2: "Partly cloudy ⛅",
        3: "Overcast ☁️",
        45: "Foggy 🌫️",
        48: "Icy fog 🌫️",
        51: "Light drizzle 🌦️",
        53: "Moderate drizzle 🌦️",
        55: "Dense drizzle 🌧️",
        61: "Slight rain 🌧️",
        63: "Moderate rain 🌧️",
        65: "Heavy rain 🌧️",
        80: "Slight showers 🌦️",
        81: "Moderate showers 🌧️",
        82: "Violent showers ⛈️",
        95: "Thunderstorm ⛈️",
        96: "Thunderstorm with hail ⛈️",
        99: "Thunderstorm with heavy hail ⛈️",
    }
    return codes.get(code, "Unknown 🌡️")


if __name__ == "__main__":
    weather = fetch_weather()
    print(f"🌤️  Weather in {weather['city']}")
    print(f"  Condition   : {weather['description']}")
    print(f"  Temperature : {weather['temperature']}°C (feels like {weather['feels_like']}°C)")
    print(f"  High / Low  : {weather['temp_max']}°C / {weather['temp_min']}°C")
    print(f"  Humidity    : {weather['humidity']}%")
    print(f"  Wind        : {weather['wind_speed']} km/h")
    print(f"  Rain chance : {weather['rain_chance']}%")