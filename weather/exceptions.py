
class WeatherAppError(Exception):
    pass

class CityNotFoundError(WeatherAppError):
    pass

class WeatherAPIError(WeatherAppError):
    pass

class InvalidResponseError(WeatherAppError):
    pass