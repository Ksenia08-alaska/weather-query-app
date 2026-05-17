import django_filters
from .models import WeatherQuery

class WeatherFilter(django_filters.FilterSet):
    city = django_filters.CharFilter(field_name='city_name', lookup_expr='icontains', label='Город')
    date_from = django_filters.DateFilter(field_name='timestamp', lookup_expr='gte', label='От даты')
    date_to = django_filters.DateFilter(field_name='timestamp', lookup_expr='lte', label='До даты')

    class Meta:
        model = WeatherQuery
        fields = ['city', 'date_from', 'date_to']