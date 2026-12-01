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