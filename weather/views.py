from django.http import JsonResponse
from weather.services import get_city_weather
from django.shortcuts import render
from .exceptions import WeatherAPIError, InvalidResponseError, CityNotFoundError
import logging

logger = logging.getLogger(__name__)

def weather_view(request):
    city = request.GET.get("city","").strip()
    if not city:
        return JsonResponse({"error": "city parameter is required"}, status=400)
    
    try:
        city_weather = get_city_weather(city)

    except WeatherAPIError:
        logger.exception("Weather API request failed")
        return JsonResponse({"error": "Weather service is temporarily unavailable"}, status=503)
    
    except CityNotFoundError:
        logger.info("City %s not found", city)
        return JsonResponse({"error": "City not found"}, status=404)
    
    except InvalidResponseError:
        logger.exception("Invalid response from weather API")
        return JsonResponse({"error": "Unable to process weather information"}, status=502)
    
    logger.info("Retrieved %s weather successfully", city)
    return JsonResponse(city_weather)

def home_view(request):
    city = request.GET.get("city","").strip()
    if not city:
        return render(request, 'weather/home.html' )

    try:
        city_weather = get_city_weather(city)

    except WeatherAPIError:
        logger.exception("Weather API request failed")
        context = {"error": "Weather service is temporarily unavailable"}
        return render(request,'weather/home.html', context, status=503)
    
    except CityNotFoundError:
        logger.info("City %s not found", city)
        context = {"error": "City not found"}
        return render(request,'weather/home.html', context, status=404)
    
    except InvalidResponseError:
        logger.exception("Invalid response from weather API")
        context = {"error": "Unable to process weather information"}
        return render(request,'weather/home.html', context, status=502)

    logger.info("Retrieved %s weather successfully", city)
    context = {"weather": city_weather}
    return render(request, 'weather/home.html',context)
