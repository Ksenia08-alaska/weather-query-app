import os
import requests
import time
import logging
from django.utils import timezone
from datetime import timedelta
from .models import WeatherQuery

logger = logging.getLogger(__name__)

def get_weather_for_city(city, units):
    start_time = time.time()
    logger.info(f"event=request_start city={city} units={units}")

    # Логика кеширования (5 минут)
    threshold = timezone.now() - timedelta(minutes=5)
    cached_query = WeatherQuery.objects.filter(
        city_name__iexact=city, 
        units=units, 
        timestamp__gte=threshold
    ).first()

    if cached_query:
        logger.info(f"event=request_end status=success source=cache")
        return WeatherQuery.objects.create(
            city_name=cached_query.city_name,
            temperature=cached_query.temperature,
            description=cached_query.description,
            units=units,
            is_from_cache=True
        )

    # Запрос к внешнему API
    api_key = os.getenv('WEATHER_API_KEY')
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units={units}"
    
    try:
        api_start = time.time()
        response = requests.get(url, timeout=10)
        latency = round(time.time() - api_start, 3)
        
        logger.info(f"event=external_api_call latency={latency}s status={response.status_code}")

        if response.status_code == 200:
            data = response.json()
            query = WeatherQuery.objects.create(
                city_name=data['name'],
                temperature=data['main']['temp'],
                description=data['weather'][0]['description'],
                units=units,
                is_from_cache=False
            )
            logger.info(f"event=request_end status=success duration={round(time.time() - start_time, 3)}s")
            return query
    except Exception as e:
        logger.error(f"event=request_error error={str(e)}")
        return None