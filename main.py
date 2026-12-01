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
            "current": "temperature_2m,apparent_temperature"
        }

        weather_response = requests.get(
            weather_url, params=weather_params
        )

        if weather_response.status_code == 200:
            weather_data = weather_response.json()
            weather_results = weather_data.get("current")
            if weather_results:
                temperature = {
                    "temperature_data" : weather_results.get("temperature_2m"),
                    "feels_like" : weather_results.get("apparent_temperature")           
                }
                return temperature
            else:
                print("Temperature for city not found")
                return None
        
        else:
            print("Weather API error:", weather_response.status_code)
            return None


def main():
    
    name = input("Enter the name of the city: ")
    city = get_location(name)
    if not city:
        return

    latitude = city.get("latitude")
    longitude= city.get("longitude")
    temperature = get_weather(latitude,longitude)
    if not temperature:
        return

    print(f"""
City: {city.get("city")}
Country: {city.get("country")}
Temperature: {temperature.get("temperature_data")}
Feels like: {temperature.get("feels_like")}
""")

if __name__ == "__main__":
    main()