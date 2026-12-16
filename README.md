
# WeatherApp

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.x-092E20?logo=django&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-37%20passing-brightgreen)
![Version](https://img.shields.io/badge/Version-1.0.0-blue)

A Django-based weather application that provides current weather conditions and daily forecasts using the Open-Meteo API.

WeatherApp was developed as a hands-on backend learning project, with a focus on software architecture, external API integration, data validation, error handling, automated testing, and maintainability.

## Features

- Search for cities worldwide.
- Current temperature and apparent temperature.
- Relative humidity.
- Daily minimum and maximum temperatures.
- Daily maximum precipitation probability.
- Multi-day weather forecast.
- Web interface for weather searches.
- JSON API endpoint.
- Custom exception handling.
- External API response validation.
- Application logging.
- Environment-based configuration.
- Automated test suite.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| Django | Web framework |
| Requests | External HTTP requests |
| Open-Meteo | Geocoding and weather data |
| python-dotenv | Environment variable management |
| HTML / CSS | User interface |
| unittest | Automated testing |
| unittest.mock | Dependency mocking |
| Git / GitHub | Version control |

## Software Architecture

WeatherApp follows a layered approach based on separation of concerns.

The application separates HTTP request handling, business logic, external API communication, and data validation.

The Facade design pattern provides a simplified interface for accessing weather information without exposing the underlying service coordination to the views.

```mermaid
flowchart TD
    A[User / API Client] --> B[Django URL Router]
    B --> C[Views]
    C --> D["Facade: get_city_weather()"]
    D --> E["get_location()"]
    D --> F["get_weather()"]
    E --> G["request_json()"]
    F --> G
    E --> H["Numeric Validation"]
    F --> H
    G --> I[Open-Meteo API]
    C --> J[HTML / JSON Response]
    C --> K[Application Logger]
```

### Architectural Principles

- **Separation of Concerns:** Each component has a defined responsibility.
- **Service Layer:** Application logic is separated from Django views.
- **Facade Pattern:** Provides a unified interface for weather information retrieval.
- **DRY:** Reusable helpers reduce duplicated HTTP and validation logic.
- **Guard Clauses:** Invalid conditions are handled early.
- **Exception Propagation:** Technical failures are translated into application-specific exceptions.
- **Testability:** Components can be tested independently using mocked dependencies.

## Project Structure

```text
WeatherApp/
├── weather/
│   ├── templates/
│   │   └── weather/
│   │       └── home.html
│   ├── exceptions.py
│   ├── services.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

Simplified structure showing the main application components.

### Component Responsibilities

| Component | Responsibility |
|---|---|
| services.py | API integration, validation and application logic |
| exceptions.py | Application-specific exceptions |
| views.py | HTTP request handling and response generation |
| urls.py | URL routing |
| tests.py | Automated tests |
| settings.py | Application configuration and logging |

## External API Integration

WeatherApp uses two Open-Meteo services:

### Geocoding API

Converts a city name into geographical coordinates.

https://geocoding-api.open-meteo.com/v1/search

### Forecast API

Retrieves current weather conditions and daily forecasts based on geographical coordinates.

https://api.open-meteo.com/v1/forecast

Weather information is retrieved through a reusable HTTP request helper with timeout management, exception handling, and response validation.

## API Documentation

### Weather Endpoint

```http
GET /weather/?city=Buenos%20Aires
```

### Query Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| city | string | Yes | Name of the city to search |

### Example Request

```bash
curl "http://127.0.0.1:8000/weather/?city=Buenos%20Aires"
```

### Response Data

A successful response includes:

- City and country.
- Current temperature.
- Apparent temperature.
- Relative humidity.
- Timezone.
- Current-day weather information.
- Upcoming daily forecasts.

### HTTP Status Codes

| Status | Description |
|---|---|
| 200 OK | Weather information retrieved successfully |
| 400 Bad Request | Required city parameter is missing |
| 404 Not Found | City could not be found |
| 502 Bad Gateway | External API returned invalid data |
| 503 Service Unavailable | External weather service is unavailable |

## Error Handling

WeatherApp implements a custom exception hierarchy to distinguish different application failures.

```mermaid
classDiagram
    Exception <|-- WeatherAppError
    WeatherAppError <|-- CityNotFoundError
    WeatherAppError <|-- WeatherAPIError
    WeatherAppError <|-- InvalidResponseError
```

| Exception | Responsibility |
|---|---|
| WeatherAppError | Base application exception |
| CityNotFoundError | City lookup returned no results |
| WeatherAPIError | HTTP, connection or timeout failure |
| InvalidResponseError | Invalid JSON or unexpected response data |

Exceptions are handled at the appropriate application layer and translated into meaningful HTTP responses or user-facing error messages.

## Data Validation

External API responses are validated before being processed.

Validation includes:

- Expected response structures.
- Required weather information.
- Numeric data types.
- Boolean rejection in numeric fields.
- Latitude and longitude ranges.
- Humidity percentage ranges.
- Precipitation probability ranges.
- Forecast array lengths and consistency.

This approach reduces the risk of unexpected external data causing application failures.

## Logging

WeatherApp uses Python's built-in logging module integrated with Django's logging configuration.

Application logs include:

- Successful weather searches.
- Cities that could not be found.
- External API failures.
- Invalid response errors.
- Exception tracebacks for technical failures.

Example:

```text
2026-12-16 17:06:02 | INFO | weather.views | Retrieved Buenos Aires weather successfully
```

## Configuration and Security

Sensitive configuration is managed through environment variables instead of hardcoded values.

The application uses:

- SECRET_KEY
- DEBUG
- ALLOWED_HOSTS

The local `.env` file is excluded from version control.

An `.env.example` file is provided as a configuration template.

Debug mode is disabled by default when the DEBUG environment variable is not defined.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/0nileo/WeatherApp.git
cd WeatherApp
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Generate a new Django secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Configure the `.env` file:

```dotenv
SECRET_KEY='your-generated-secret-key'
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

Never commit the actual `.env` file to version control.

### 6. Apply Django migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

## Automated Testing

WeatherApp includes 37 automated tests organized into seven test classes.

| Test Class | Tests |
|---|---:|
| NumericValidationTests | 8 |
| RequestJsonTests | 6 |
| LocationTests | 5 |
| WeatherTests | 6 |
| CityWeatherTests | 2 |
| WeatherViewTests | 5 |
| HomeViewTests | 5 |
| **Total** | **37** |

The test suite verifies:

- Numeric validation.
- Successful HTTP requests.
- Connection failures and timeouts.
- Invalid JSON responses.
- Geographical data validation.
- Weather data validation.
- Service coordination.
- HTTP status codes.
- HTML template rendering.

External dependencies are mocked to provide deterministic and repeatable tests without relying on an internet connection or the availability of Open-Meteo.

### Testing Tools and Techniques

- Django SimpleTestCase.
- Python unittest.mock.
- Mock and patch.
- Return values and side effects.
- Exception assertions.
- Interaction verification.
- Test fixtures.
- Django Test Client.
- Arrange, Act, Assert pattern.

### Run the test suite

```bash
python manage.py test weather
```

For detailed output:

```bash
python manage.py test weather -v 2
```

### Verified Test Results

```text
Found 37 test(s).
System check identified no issues (0 silenced).

----------------------------------------------------------------------
Ran 37 tests in 0.184s

OK
```

Execution time may vary depending on the environment.

## Learning Objectives

This project was developed to strengthen practical backend development and software engineering skills, including:

- Python programming.
- Django application development.
- REST-oriented API development.
- External API consumption.
- HTTP request and response handling.
- Software architecture and design patterns.
- Data validation.
- Exception handling.
- Application logging.
- Automated testing and mocking.
- Environment variable management.
- Version control with Git and GitHub.
- Technical documentation.

## AI-Assisted Development

WeatherApp was developed as a hands-on learning project with the assistance of ChatGPT as a learning and development tool.

AI assistance was used to explore technical concepts, discuss architectural decisions, review code, investigate errors, support implementation, and improve development practices.

The development process focused on understanding the underlying logic, evaluating implementation decisions, and validating application behavior rather than memorizing syntax.

## Project Status

**Version 1.0.0 — Completed**

The initial project scope has been completed, including the core weather functionality, service architecture, error handling, logging, environment-based configuration, and automated testing.

This is a learning and portfolio project rather than a production deployment.

## Author

**Marcelo Juarez**

Systems Analysis Student | Backend Development

GitHub: https://github.com/0nileo

## Acknowledgements

Weather data provided by [Open-Meteo](https://open-meteo.com/).
