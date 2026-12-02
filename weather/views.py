from django.http import JsonResponse
from weather.services import get_city_weather
from django.shortcuts import render

def weather_view(request):
    city = request.GET.get("city","").strip()
    if not city:
        return JsonResponse({"error": "city parameter is required"}, status=400)
    city_weather = get_city_weather(city)
    if not city_weather:
        return JsonResponse({"error": "Could not retrieve weather information for the city requested"}, status=503)
    return JsonResponse(city_weather)

def home_view(request):
    city = request.GET.get("city","").strip()
    if not city:
        return render(request, 'weather/home.html' )
    city_weather = get_city_weather(city)

    if not city_weather:
        context = {"error": "Could not retrieve weather information for the city requested"}
        return render(request,'weather/home.html', context, status=503)
    
    context = {"weather": city_weather}
    return render(request, 'weather/home.html',context)
