from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.core.paginator import Paginator
from .services import get_weather_for_city
from .models import WeatherQuery
from .filters import WeatherFilter
import csv

try:
    from ratelimit.decorators import ratelimit
    RATELIMIT_AVAILABLE = True
except ImportError:
    RATELIMIT_AVAILABLE = False

def dummy_ratelimit(key=None, rate=None, block=None):
    def decorator(func):
        return func
    return decorator

ratelimit_decorator = ratelimit if RATELIMIT_AVAILABLE else dummy_ratelimit

@ratelimit_decorator(key='ip', rate='30/m', block=False)
def index(request):
    if RATELIMIT_AVAILABLE and getattr(request, 'limited', False):
        return HttpResponse("Too many requests. Please wait.", status=429)

    weather_data = None
    error = None
    
    if request.method == 'POST':
        city = request.POST.get('city')
        units = request.POST.get('units', 'metric')
        weather_data = get_weather_for_city(city, units)
        
        if not weather_data:
            error = "City not found or API error!"

    return render(request, 'weather/index.html', {'weather': weather_data, 'error': error})

def history(request):
    f = WeatherFilter(request.GET, queryset=WeatherQuery.objects.all())
    paginator = Paginator(f.qs, 10) 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'weather/history.html', {'filter': f, 'page_obj': page_obj})

def export_csv(request):
    f = WeatherFilter(request.GET, queryset=WeatherQuery.objects.all())
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="weather_history.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['City', 'Temp', 'Description', 'Time', 'Units', 'Cached'])
    for q in f.qs:
        writer.writerow([q.city_name, q.temperature, q.description, q.timestamp, q.units, q.is_from_cache])
    return response

def health_check(request):
    return JsonResponse({"status": "ok"})