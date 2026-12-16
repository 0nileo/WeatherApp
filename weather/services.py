import requests
from typing import TypeGuard
from .exceptions import CityNotFoundError, WeatherAPIError, InvalidResponseError

def request_json(url, params):
    try:
        response = requests.get(url, params=params, timeout = 5)
        response.raise_for_status()
        data = response.json()     
    except requests.exceptions.Timeout as error:
        raise WeatherAPIError("Request timed out") from error

    except requests.exceptions.ConnectionError as error:
        raise WeatherAPIError("Connection error") from error

    except requests.exceptions.HTTPError as error:
        raise WeatherAPIError("HTTP error") from error

    except requests.exceptions.JSONDecodeError as error:
        raise InvalidResponseError("Error decoding JSON") from error    

    if not isinstance(data, dict):
        raise InvalidResponseError("Invalid response format")

    return data

def is_valid_number(value) -> TypeGuard[int | float]:
    return isinstance(value, (int, float)) and not isinstance(value, bool)

def get_location(name):
    
    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": name,
        "count": 1,
        "language": "es",
        "format": "json"
    }

    data = request_json(url, params)

    results = data.get("results", [])

    if not isinstance(results, list):
        raise InvalidResponseError("Invalid results format")
    
    if not results:
        raise CityNotFoundError("City not found")
    
    location = results[0]
    if not isinstance(location, dict):
        raise InvalidResponseError("Invalid location format")

    location_data ={
        "city" : location.get("name"),
        "country" : location.get("country"),
        "latitude" : location.get("latitude"),
        "longitude" : location.get("longitude")
        }

    latitude = location_data["latitude"]
    longitude = location_data["longitude"]

    if not is_valid_number(latitude) or not is_valid_number(longitude):
        raise InvalidResponseError("Invalid latitude or longitude format")

    if not -90 <= latitude <= 90:
        raise InvalidResponseError("latitude out of range")

    if not -180 <= longitude <= 180:
        raise InvalidResponseError("longitude out of range")
    
    return location_data

    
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

    weather_data = request_json(weather_url, weather_params)

    current_results = weather_data.get("current", {})
    daily_results = weather_data.get("daily",  {})

    if not isinstance(current_results, dict) or not isinstance(daily_results, dict):
        raise InvalidResponseError("Invalid results format")

    if not current_results or not daily_results:
        raise InvalidResponseError("Weather information not found")

    current_temperature = current_results.get("temperature_2m")
    current_feels_like = current_results.get("apparent_temperature")
    current_humidity = current_results.get("relative_humidity_2m")
    timezone = weather_data.get("timezone", "")

    if not is_valid_number(current_temperature):
        raise InvalidResponseError("Invalid temperature now format")

    if not is_valid_number(current_feels_like):
        raise InvalidResponseError("Invalid feels like format")
    
    if not is_valid_number(current_humidity):
        raise InvalidResponseError("Invalid humidity format")

    if not 0 <= current_humidity <= 100:
        raise InvalidResponseError("Humidity out of range")

    if not isinstance(timezone, str) or not timezone:
        raise InvalidResponseError("invalid timezone format")
    
    weather_info = {
        "temperature_now": current_temperature,
        "feels_like": current_feels_like,
        "humidity": current_humidity,
        "timezone": timezone
            }

    daily_time = daily_results.get("time", [])
    daily_max_temp = daily_results.get("temperature_2m_max", [])
    daily_min_temp = daily_results.get("temperature_2m_min", [])
    daily_rain = daily_results.get("precipitation_probability_max", [])

    if not isinstance(daily_time, list) or not isinstance(daily_max_temp, list) or not isinstance(daily_min_temp, list) or not isinstance(daily_rain, list):
        raise InvalidResponseError("Invalid daily data format")

    if not daily_time or not daily_max_temp or not daily_min_temp or not daily_rain:
        raise InvalidResponseError("Daily data lists are empty")

    if not all(isinstance(day, str) for day in daily_time):
        raise InvalidResponseError("Invalid daily time format")
    
    if not all(is_valid_number(max_temp) for max_temp in daily_max_temp):
        raise InvalidResponseError("Invalid daily max temperature format")

    if not all(is_valid_number(min_temp) for min_temp in daily_min_temp):
        raise InvalidResponseError("Invalid daily min temperature format")

    if not all(is_valid_number(rain)
               and 0 <= rain <= 100
               for rain in daily_rain):
        raise InvalidResponseError("Invalid daily rain format")

    if not len(daily_time) == len(daily_max_temp) == len(daily_min_temp) == len(daily_rain):
        raise InvalidResponseError("Daily data lists are not of equal length")
    
    forecasts = []

    for day, max_temp, min_temp, rain in zip(
        daily_time, daily_max_temp, daily_min_temp, daily_rain):

        forecast = {
            "day": day,
            "max": max_temp,
            "min": min_temp,
            "rain": rain
                }
        forecasts.append(forecast)

    weather_info["today"] = forecasts[0]
    weather_info["forecasts"] = forecasts[1:]

    return weather_info
    


def get_city_weather(name):
    city = get_location(name)

    latitude = city.get("latitude")
    longitude = city.get("longitude")

    weather = get_weather(latitude, longitude)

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