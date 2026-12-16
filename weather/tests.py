
import requests

from unittest.mock import Mock, patch
from django.test import SimpleTestCase

from .services import (
    is_valid_number,
    request_json,
    get_location,
    get_weather,
    get_city_weather,
)

from .exceptions import (
    WeatherAPIError,
    InvalidResponseError,
    CityNotFoundError,
)


# ============================================================
# 1. NUMERIC VALIDATION TESTS
# Validate accepted and rejected numeric types.
# ============================================================

class NumericValidationTests(SimpleTestCase):

    def test_number_is_int(self):
        self.assertTrue(is_valid_number(10))

    def test_number_not_boolean_true(self):
        self.assertFalse(is_valid_number(True))

    def test_number_not_boolean_false(self):
        self.assertFalse(is_valid_number(False))

    def test_number_is_float(self):
        self.assertTrue(is_valid_number(20.5))

    def test_number_equals_0(self):
        self.assertTrue(is_valid_number(0))

    def test_number_is_negative(self):
        self.assertTrue(is_valid_number(-10))

    def test_number_is_string(self):
        self.assertFalse(is_valid_number("25"))

    def test_number_is_none(self):
        self.assertFalse(is_valid_number(None))


# ============================================================
# 2. REQUEST JSON TESTS
# Simulate HTTP requests, responses and exceptions.
# ============================================================

class RequestJsonTests(SimpleTestCase):

    def test_successful_request(self):
        url = "https://example.com/weather"
        params = {"city": "Buenos Aires"}
        expected = {"temperature": 25}

        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = expected

        with patch("weather.services.requests.get") as mock_get:
            mock_get.return_value = mock_response

            result = request_json(url, params)

            self.assertEqual(result, expected)

            mock_get.assert_called_once_with(
                url, params=params, timeout=5
            )

            mock_response.raise_for_status.assert_called_once()
            mock_response.json.assert_called_once()

    def test_request_timeout(self):
        with patch("weather.services.requests.get") as mock_get:
            mock_get.side_effect = requests.exceptions.Timeout

            with self.assertRaises(WeatherAPIError):
                request_json("https://example.com", {})

    def test_connection_error(self):
        with patch("weather.services.requests.get") as mock_get:
            mock_get.side_effect = requests.exceptions.ConnectionError

            with self.assertRaises(WeatherAPIError):
                request_json("https://example.com", {})

    def test_http_error(self):
        mock_response = Mock()

        mock_response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError
        )

        with patch("weather.services.requests.get") as mock_get:
            mock_get.return_value = mock_response

            with self.assertRaises(WeatherAPIError):
                request_json("https://example.com", {})

    def test_invalid_json(self):
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None

        mock_response.json.side_effect = (
            requests.exceptions.JSONDecodeError(
                "Invalid JSON", "", 0
            )
        )

        with patch("weather.services.requests.get") as mock_get:
            mock_get.return_value = mock_response

            with self.assertRaises(InvalidResponseError):
                request_json("https://example.com", {})

    def test_invalid_response_format(self):
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = [10, 20, 30]

        with patch("weather.services.requests.get") as mock_get:
            mock_get.return_value = mock_response

            with self.assertRaises(InvalidResponseError):
                request_json("https://example.com", {})


# ============================================================
# 3. LOCATION TESTS
# Validate geocoding responses and geographical coordinates.
# ============================================================

class LocationTests(SimpleTestCase):

    def test_valid_location(self):
        data = {
            "results": [
                {
                    "name": "Buenos Aires",
                    "country": "Argentina",
                    "latitude": -34.6,
                    "longitude": -58.4
                }
            ]
        }

        with patch("weather.services.request_json") as mock_request:
            mock_request.return_value = data

            result = get_location("Buenos Aires")

            self.assertEqual(result["city"], "Buenos Aires")
            self.assertEqual(result["country"], "Argentina")
            self.assertEqual(result["latitude"], -34.6)
            self.assertEqual(result["longitude"], -58.4)

    def test_city_not_found(self):
        with patch("weather.services.request_json") as mock_request:
            mock_request.return_value = {}

            with self.assertRaises(CityNotFoundError):
                get_location("Unknown City")

    def test_invalid_results(self):
        with patch("weather.services.request_json") as mock_request:
            mock_request.return_value = {
                "results": "invalid"
            }

            with self.assertRaises(InvalidResponseError):
                get_location("Buenos Aires")

    def test_missing_coordinates(self):
        with patch("weather.services.request_json") as mock_request:
            mock_request.return_value = {
                "results": [
                    {"name": "Buenos Aires"}
                ]
            }

            with self.assertRaises(InvalidResponseError):
                get_location("Buenos Aires")

    def test_invalid_coordinate_range(self):
        with patch("weather.services.request_json") as mock_request:
            mock_request.return_value = {
                "results": [
                    {
                        "name": "Buenos Aires",
                        "country": "Argentina",
                        "latitude": 100,
                        "longitude": -58.4
                    }
                ]
            }

            with self.assertRaises(InvalidResponseError):
                get_location("Buenos Aires")


# ============================================================
# 4. WEATHER TESTS
# Validate current weather and daily forecast data.
# ============================================================

class WeatherTests(SimpleTestCase):

    def setUp(self):
        self.data = {
            "timezone": "America/Argentina/Buenos_Aires",
            "current": {
                "temperature_2m": 25,
                "apparent_temperature": 27,
                "relative_humidity_2m": 70
            },
            "daily": {
                "time": [
                    "2026-12-16",
                    "2026-12-17"
                ],
                "temperature_2m_max": [28, 30],
                "temperature_2m_min": [18, 20],
                "precipitation_probability_max": [10, 40]
            }
        }

    def test_valid_weather(self):
        with patch("weather.services.request_json") as mock_request:
            mock_request.return_value = self.data

            result = get_weather(-34.6, -58.4)

            self.assertEqual(result["temperature_now"], 25)
            self.assertEqual(result["feels_like"], 27)
            self.assertEqual(result["humidity"], 70)
            self.assertEqual(len(result["forecasts"]), 1)

    def test_missing_current_data(self):
        del self.data["current"]

        with patch("weather.services.request_json") as mock_request:
            mock_request.return_value = self.data

            with self.assertRaises(InvalidResponseError):
                get_weather(-34.6, -58.4)

    def test_invalid_temperature(self):
        self.data["current"]["temperature_2m"] = "25"

        with patch("weather.services.request_json") as mock_request:
            mock_request.return_value = self.data

            with self.assertRaises(InvalidResponseError):
                get_weather(-34.6, -58.4)

    def test_invalid_humidity(self):
        self.data["current"]["relative_humidity_2m"] = 150

        with patch("weather.services.request_json") as mock_request:
            mock_request.return_value = self.data

            with self.assertRaises(InvalidResponseError):
                get_weather(-34.6, -58.4)

    def test_invalid_daily_lengths(self):
        self.data["daily"]["temperature_2m_max"] = [28]

        with patch("weather.services.request_json") as mock_request:
            mock_request.return_value = self.data

            with self.assertRaises(InvalidResponseError):
                get_weather(-34.6, -58.4)

    def test_invalid_rain_probability(self):
        self.data["daily"]["precipitation_probability_max"] = [
            10, 150
        ]

        with patch("weather.services.request_json") as mock_request:
            mock_request.return_value = self.data

            with self.assertRaises(InvalidResponseError):
                get_weather(-34.6, -58.4)


# ============================================================
# 5. FACADE TESTS
# Verify coordination between location and weather services.
# ============================================================

class CityWeatherTests(SimpleTestCase):

    def test_successful_city_weather(self):
        location = {
            "city": "Buenos Aires",
            "country": "Argentina",
            "latitude": -34.6,
            "longitude": -58.4
        }

        weather = {
            "temperature_now": 25,
            "feels_like": 27,
            "humidity": 70,
            "timezone": "America/Argentina/Buenos_Aires",
            "today": {},
            "forecasts": []
        }

        with patch("weather.services.get_location") as mock_location:
            with patch("weather.services.get_weather") as mock_weather:

                mock_location.return_value = location
                mock_weather.return_value = weather

                result = get_city_weather("Buenos Aires")

                self.assertEqual(result["city"], "Buenos Aires")
                self.assertEqual(result["country"], "Argentina")
                self.assertEqual(result["temperature_now"], 25)
                self.assertEqual(result["feels_like"], 27)
                self.assertEqual(result["humidity"], 70)

                mock_location.assert_called_once_with(
                    "Buenos Aires"
                )

                mock_weather.assert_called_once_with(
                    -34.6, -58.4
                )

    def test_city_not_found_propagates(self):
        with patch("weather.services.get_location") as mock_location:
            with patch("weather.services.get_weather") as mock_weather:

                mock_location.side_effect = CityNotFoundError(
                    "City not found"
                )

                with self.assertRaises(CityNotFoundError):
                    get_city_weather("Unknown City")

                mock_weather.assert_not_called()


# ============================================================
# 6. WEATHER API VIEW TESTS
# Verify JSON responses and HTTP status codes.
# ============================================================

class WeatherViewTests(SimpleTestCase):

    def test_missing_city_parameter(self):
        response = self.client.get("/weather/")

        self.assertEqual(response.status_code, 400)

    def test_successful_weather_request(self):
        with patch("weather.views.get_city_weather") as mock_service:

            mock_service.return_value = {
                "city": "Buenos Aires",
                "temperature_now": 25
            }

            response = self.client.get(
                "/weather/", {"city": "Buenos Aires"}
            )

            self.assertEqual(response.status_code, 200)

            self.assertEqual(
                response.json()["temperature_now"], 25
            )

    def test_city_not_found(self):
        with patch("weather.views.get_city_weather") as mock_service:

            mock_service.side_effect = CityNotFoundError(
                "City not found"
            )

            response = self.client.get(
                "/weather/", {"city": "Unknown City"}
            )

            self.assertEqual(response.status_code, 404)

    def test_weather_api_unavailable(self):
        with patch("weather.views.get_city_weather") as mock_service:

            mock_service.side_effect = WeatherAPIError(
                "Service unavailable"
            )

            response = self.client.get(
                "/weather/", {"city": "Buenos Aires"}
            )

            self.assertEqual(response.status_code, 503)

    def test_invalid_api_response(self):
        with patch("weather.views.get_city_weather") as mock_service:

            mock_service.side_effect = InvalidResponseError(
                "Invalid response"
            )

            response = self.client.get(
                "/weather/", {"city": "Buenos Aires"}
            )

            self.assertEqual(response.status_code, 502)


# ============================================================
# 7. HOME VIEW TESTS
# Verify HTML rendering, city searches and error handling.
# ============================================================

class HomeViewTests(SimpleTestCase):

    def test_homepage_without_search(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)

        self.assertTemplateUsed(
            response, "weather/home.html"
        )

    def test_successful_city_search(self):
        with patch("weather.views.get_city_weather") as mock_service:

            mock_service.return_value = {
                "city": "Buenos Aires",
                "country": "Argentina",
                "temperature_now": 25,
                "feels_like": 27,
                "humidity": 70,
                "timezone": "America/Argentina/Buenos_Aires",
                "today": {
                    "day": "2026-12-16",
                    "max": 28,
                    "min": 18,
                    "rain": 10
                },
                "forecasts": []
            }

            response = self.client.get(
                "/", {"city": "Buenos Aires"}
            )

            self.assertEqual(response.status_code, 200)

            self.assertTemplateUsed(
                response, "weather/home.html"
            )

            self.assertContains(response, "Buenos Aires")

    def test_city_not_found(self):
        with patch("weather.views.get_city_weather") as mock_service:

            mock_service.side_effect = CityNotFoundError(
                "City not found"
            )

            response = self.client.get(
                "/", {"city": "Unknown City"}
            )

            self.assertEqual(response.status_code, 404)

    def test_weather_api_unavailable(self):
        with patch("weather.views.get_city_weather") as mock_service:

            mock_service.side_effect = WeatherAPIError(
                "Service unavailable"
            )

            response = self.client.get(
                "/", {"city": "Buenos Aires"}
            )

            self.assertEqual(response.status_code, 503)

    def test_invalid_api_response(self):
        with patch("weather.views.get_city_weather") as mock_service:

            mock_service.side_effect = InvalidResponseError(
                "Invalid response"
            )

            response = self.client.get(
                "/", {"city": "Buenos Aires"}
            )

            self.assertEqual(response.status_code, 502)
