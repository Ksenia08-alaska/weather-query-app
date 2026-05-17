from django.db import models

class WeatherQuery(models.Model):
    #noqa
    city_name = models.CharField(max_length=255)
    temperature = models.FloatField()
    description = models.CharField(max_length=255)
    units = models.CharField(max_length=10)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_from_cache = models.BooleanField(default=False)

    class Meta:
        ordering = ['-timestamp']