import requests
from pprint import pprint

def get_location(name):
    
    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": name,
        "count": 1,
        "language": "es",
        "format": "json"
    }

    try:
        response = requests.get(url, params=params, timeout = 5)
        response.raise_for_status()
        data = response.json()     
    except requests.exceptions.Timeout as error:
        print("Request timed out:", error)
        return None

    except requests.exceptions.ConnectionError as error:
        print("Connection error:", error)
        return None

    except requests.exceptions.HTTPError as error:
        print("HTTP error:",error)
        return None

    except requests.exceptions.JSONDecodeError as error:
        print("Error decoding JSON:", error)
        return None

    if not isinstance(data, dict):
        print("Invalid response format")
        return None
    
    results = data.get("results", [])

    if not isinstance(results, list):
        print("Invalid results format")
        return None  
    
    if not results:
        print("City not found")
        return None  
    
    location = results[0]
    if not isinstance(location, dict):
        print("Invalid location format")
        return None
    
    location_data ={
        "city" : location.get("name"),
        "country" : location.get("country"),
        "latitude" : location.get("latitude"),
        "longitude" : location.get("longitude")
        }

    if isinstance(location_data["latitude"], bool) or isinstance(location_data["longitude"], bool):
        print("Invalid latitude or longitude format")
        return None

    if not isinstance(location_data["latitude"], (int, float)) or not isinstance(location_data["longitude"], (int, float)):
        print("Invalid latitude or longitude format")
        return None

    latitude = location_data["latitude"]
    longitude = location_data["longitude"]

    if not -90 <= latitude <= 90:
        print("latitude out of range")
        return None
    if not -180 <= longitude <= 180:
        print("longitude out of range")
        return None
    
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

    try:

        weather_response = requests.get(
            weather_url, params=weather_params, timeout = 5
        )
        weather_response.raise_for_status()
        weather_data = weather_response.json()

    except requests.exceptions.Timeout as error:
        print("Request timed out:", error)
        return None

    except requests.exceptions.ConnectionError as error:
        print("Connection error:", error)
        return None

    except requests.exceptions.HTTPError as error:
        print("HTTP error:", error)
        return None

    except requests.exceptions.JSONDecodeError as error:
        print("Error decoding JSON:", error)
        return None

    if not isinstance(weather_data, dict):
        print("Invalid response format")
        return None

    current_results = weather_data.get("current", {})
    daily_results = weather_data.get("daily",  {})

    if not isinstance(current_results, dict) or not isinstance(daily_results, dict):
        print("Invalid results format")
        return None

    if not current_results or not daily_results:
        print("Weather information not found")
        return None

    current_temperature = current_results.get("temperature_2m")
    current_feels_like = current_results.get("apparent_temperature")
    current_humidity = current_results.get("relative_humidity_2m")
    timezone = weather_data.get("timezone", "")

    if not isinstance(current_temperature, (int, float)) or isinstance(current_temperature, bool):
        print("Invalid temperature now format")
        return None

    if not isinstance(current_feels_like, (int, float)) or isinstance(current_feels_like, bool):
        print("Invalid feels like format")
        return None
    
    if not isinstance(current_humidity, (int, float)) or isinstance(current_humidity, bool):
        print("Invalid humidity format")
        return None

    if not 0 <= current_humidity <= 100:
        print("Humidity out of range")
        return None

    if not isinstance(timezone, str) or not timezone:
        print("invalid timezone format")
        return None
    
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
        print("Invalid daily data format")
        return None

    if not daily_time or not daily_max_temp or not daily_min_temp or not daily_rain:
        print("Daily data lists are empty")
        return None

    if not all(isinstance(day, str) for day in daily_time):
        print("Invalid daily time format")
        return None
    
    if not all(isinstance(max_temp, (int, float)) 
               and not isinstance(max_temp, bool)
               for max_temp in daily_max_temp):
        print("Invalid daily max temperature format")
        return None

    if not all(isinstance(min_temp, (int, float)) 
               and not isinstance(min_temp, bool)
               for min_temp in daily_min_temp):
        print("Invalid daily min temperature format")
        return None

    if not all(isinstance(rain, (int, float)) 
               and not isinstance(rain, bool)
               and 0 <= rain <= 100
               for rain in daily_rain):
        print("Invalid daily rain format")
        return None

    if not len(daily_time) == len(daily_max_temp) == len(daily_min_temp) == len(daily_rain):
        print("Daily data lists are not of equal length")
        return None
    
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

