# WeatherApp

**Version 0.8 — Core features implemented**

WeatherApp is a personal backend development project built with Python and Django. It allows users to search for a city and retrieve weather information using the Open-Meteo APIs.

The goal is to gain practical experience consuming external REST APIs, processing JSON responses, designing reusable services, and integrating backend logic with a web interface. The project intentionally keeps its architecture simple and introduces design patterns only where they solve a concrete problem.

## Preview

<p align="center">
  <img src="docs/weatherapp-preview.webp" alt="WeatherApp dashboard showing Buenos Aires, current weather and four-day forecast" width="650">
</p>

*Screenshot from a local development session.*

## Current features

- City search and geographic coordinate lookup using the Open-Meteo Geocoding API.
- Current temperature, apparent temperature and relative humidity.
- Daily minimum and maximum temperatures for today and the next four days.
- Peak hourly precipitation probability for each day.
- Responsive dashboard with a current-weather card and four forecast cards.
- Local dates and time zone for the searched city.
- Django web interface with a city search form and server-side rendering.
- JSON endpoint for programmatic access to weather information.
- Basic input validation and HTTP error responses.
- Reusable service layer with a facade that coordinates both external APIs.

## Technology stack

- Python
- Django
- Requests
- HTML, CSS and Django Template Language
- Open-Meteo Geocoding and Weather Forecast APIs
- Git and GitHub

No external API key is required for the Open-Meteo public non-commercial API. Weather data is retrieved on demand; the application does not need to persist weather records in a database.

## Architecture

```mermaid
flowchart TD
    A[Browser or API client] --> B[Django URL routing]
    B --> C[home_view]
    B --> D[weather_view]
    C --> E[get_city_weather - Facade]
    D --> E
    E --> F[get_location]
    E --> G[get_weather]
    F --> H[Geocoding API]
    G --> I[Forecast API]
```

- **Service Layer:** keeps external API integration and application operations separate from HTTP views.
- **Facade:** `get_city_weather()` exposes a single operation that coordinates location lookup and weather retrieval.
- **Data Mapping:** `get_weather()` groups daily API arrays into dictionaries using `zip()` and separates today from future days using indexing and slicing.
- **Thin Views:** views handle input validation and HTTP responses while delegating weather retrieval to services.
- **Server-side rendering:** Django templates present the same service data as HTML, while the API endpoint returns JSON.

## Project structure

```text
WeatherApp/
├── WeatherApp/       # Django project configuration
├── weather/          # Weather application
│   ├── services.py   # External API integration and facade
│   ├── views.py      # HTTP views
│   ├── urls.py       # Application routes
│   ├── templates/    # Django templates
│   └── static/       # Stylesheets and static assets
├── docs/            # Dashboard screenshot
├── README.md
├── manage.py
├── main.py
└── requirements.txt
```

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/0nileo/WeatherApp.git
cd WeatherApp
```

### 2. Create and activate a virtual environment

Windows (PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies and initialize Django

Use a Python version compatible with the dependencies in `requirements.txt`.

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### 4. Open the application

Visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/) and search for a city.

## API usage

**GET `/weather/?city=<city_name>`**

Example:

```bash
curl "http://127.0.0.1:8000/weather/?city=Buenos%20Aires"
```

Example response (illustrative values; the response schema may evolve during development):

```json
{
  "city": "Buenos Aires",
  "country": "Argentina",
  "temperature_now": 24.4,
  "feels_like": 25.1,
  "humidity": 57,
  "timezone": "America/Argentina/Buenos_Aires",
  "today": {"day": "2026-12-10", "max": 27.9, "min": 17.2, "rain": 100},
  "forecasts": [
    {"day": "2026-12-11", "max": 25.3, "min": 20.5, "rain": 37},
    {"day": "2026-12-12", "max": 27.4, "min": 21.3, "rain": 10},
    {"day": "2026-12-13", "max": 28.8, "min": 21.4, "rain": 19},
    {"day": "2026-12-14", "max": 27.1, "min": 19.7, "rain": 60}
  ]
}
```

Temperatures are in degrees Celsius. Humidity and `rain` are percentages; `rain` is the highest hourly precipitation probability for the day, not accumulated rainfall or the probability of any rain during the entire day.

| Status | Meaning |
| --- | --- |
| 200 | Weather data retrieved successfully |
| 400 | Missing or empty city parameter |
| 503 | Weather data unavailable; currently also used for unsuccessful city lookups |

### Manual testing

| Request | Expected result |
| --- | --- |
| `/` | Search form |
| `/?city=Tokyo` | Weather information rendered as HTML |
| `/weather/?city=Tokyo` | JSON response |
| `/weather/` | HTTP 400 |
| `/weather/?city=asdfghjkl` | Controlled error response |

The service can also be tested independently using the Django shell:

```bash
python manage.py shell
```

```python
from weather.services import get_city_weather
get_city_weather("Buenos Aires")
```

## Roadmap to v1.0

- [x] Integrate geocoding and weather forecast APIs.
- [x] Implement reusable service functions and a facade.
- [x] Create a JSON endpoint and web interface.
- [x] Add basic input validation and error responses.
- [x] Add relative humidity and daily peak precipitation probability.
- [x] Display today's minimum and maximum temperatures.
- [x] Display a forecast for the next four days.
- [x] Implement forecast cards and responsive CSS.
- [ ] Verify mobile layout and error states after the latest changes.
- [ ] Add HTTP timeouts and exception handling.
- [ ] Improve error classification and logging.
- [ ] Move sensitive configuration to environment variables and review production settings.
- [ ] Add automated tests for services and views.
- [ ] Finalize documentation and release v1.0.

Authentication, saved cities, interactive maps, notifications and hourly charts are outside the scope of v1.0.

## Development status

Core features have been implemented and the service integration and desktop dashboard have been manually verified locally. The updated JSON endpoint and mobile layout still need regression checks. This is an educational project under active development, intended for local use. The current configuration is not production-ready. Before deployment, secret management, debug settings, allowed hosts and external API failure handling must be reviewed.

## References and data attribution

Weather data provided by [Open-Meteo](https://open-meteo.com/).

- [Geocoding API documentation](https://open-meteo.com/en/docs/geocoding-api)
- [Weather Forecast API documentation](https://open-meteo.com/en/docs)
- [Django documentation](https://docs.djangoproject.com/)

