from django.http import JsonResponse
from weather.services import get_city_weather
from django.shortcuts import render
from .exceptions import WeatherAPIError, InvalidResponseError, CityNotFoundError

def weather_view(request):
    city = request.GET.get("city","").strip()
    if not city:
        return JsonResponse({"error": "city parameter is required"}, status=400)
    try:
        city_weather = get_city_weather(city)
    except WeatherAPIError:
        return JsonResponse({"error": "Weather service is temporarily unavailable"}, status=503)
    except CityNotFoundError:
        return JsonResponse({"error": "City not found"}, status=404)
    except InvalidResponseError:
        return JsonResponse({"error": "Unable to process weather information"}, status=502)
    
    return JsonResponse(city_weather)

def home_view(request):
    city = request.GET.get("city","").strip()
    if not city:
        return render(request, 'weather/home.html' )

    try:
        city_weather = get_city_weather(city)
    except WeatherAPIError:
        context = {"error": "Weather service is temporarily unavailable"}
        return render(request,'weather/home.html', context, status=503)
    except CityNotFoundError:
        context = {"error": "City not found"}
        return render(request,'weather/home.html', context, status=404)
    except InvalidResponseError:
        context = {"error": "Unable to process weather information"}
        return render(request,'weather/home.html', context, status=502)

    context = {"weather": city_weather}
    return render(request, 'weather/home.html',context)
