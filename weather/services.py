import requests

def get_location(name):
    
    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": name,
        "count": 1,
        "language": "es",
        "format": "json"
    }

    response = requests.get(url, params=params)

    if response.status_code == 200:
        data = response.json()
        results = data.get("results")
        if results:
            location = results[0]
            location_data ={
                "city" : location.get("name"),
                "country" : location.get("country"),
                "latitude" : location.get("latitude"),
                "longitude" : location.get("longitude")
            }
            return location_data

        else:
            print("City not found")
            return None
    else:
        print("Geocoding API error:", response.status_code)
        return None


def get_weather(latitude, longitude):

    weather_url = "https://api.open-meteo.com/v1/forecast"

    weather_params = {
        "longitude": longitude,
        "latitude": latitude,
        "forecast_days": 5,
        "timezone": "auto",
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_probability_max"
        ],
        "current": [
            "temperature_2m",
            "apparent_temperature",
            "relative_humidity_2m"
        ]
    }

    weather_response = requests.get(
        weather_url, params=weather_params
    )

    if weather_response.status_code == 200:
        weather_data = weather_response.json()

        current_results = weather_data.get("current")
        daily_results = weather_data.get("daily")

        if current_results and daily_results:

            weather_info = {
                "temperature_now": current_results.get("temperature_2m"),
                "feels_like": current_results.get("apparent_temperature"),
                "humidity": current_results.get("relative_humidity_2m"),
                "timezone": weather_data.get("timezone"),
            }

            forecasts = []

            for day, max_temp, min_temp, rain in zip(
                daily_results["time"], 
                daily_results["temperature_2m_max"],
                daily_results["temperature_2m_min"],
                daily_results["precipitation_probability_max"]
                ):

                forecast = {
                    "day": day,
                    "max": max_temp,
                    "min": min_temp,
                    "rain": rain
                }
                forecasts.append(forecast)

            weather_info["today"] = forecasts[0] if forecasts else None
            weather_info["forecasts"] = forecasts[1:]

            return weather_info

        else:
            print("Weather information not found")
            return None

    else:
        print("Weather API error:", weather_response.status_code)
        return None

    


def get_city_weather(name):
    city = get_location(name)

    if not city:
        return None

    latitude = city.get("latitude")
    longitude = city.get("longitude")

    weather = get_weather(latitude, longitude)

    if not weather:
        return None

    city_weather = {
        "city": city.get("city"),
        "country": city.get("country"),
        "temperature_now": weather.get("temperature_now"),
        "feels_like": weather.get("feels_like"),
        "humidity": weather.get("humidity"),
        "timezone": weather.get("timezone"),
        "today": weather.get("today"),
        "forecasts": weather.get("forecasts")
    }

    return city_weather

