from django.test import TestCase, Client
from .models import WeatherQuery
from unittest.mock import patch

class WeatherTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_health_endpoint(self):
        response = self.client.get('/health/')
        self.assertEqual(response.status_code, 200)

    @patch('weather.services.requests.get')
    def test_cache_logic(self, mock_get):
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {
            'name': 'London',
            'main': {'temp': 15},
            'weather': [{'description': 'cloudy'}]
        }

        self.client.post('/', {'city': 'London', 'units': 'metric'})
        
        first_record = WeatherQuery.objects.first()
        self.assertEqual(WeatherQuery.objects.count(), 1)
        self.assertFalse(first_record.is_from_cache)

        self.client.post('/', {'city': 'London', 'units': 'metric'})
        
        self.assertEqual(WeatherQuery.objects.count(), 2)
        
        last_record = WeatherQuery.objects.all().order_by('-id')[0]
        self.assertTrue(last_record.is_from_cache, "Вторая запись должна быть помечена как кешированная")

    def test_csv_export_status(self):
        response = self.client.get('/export/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')