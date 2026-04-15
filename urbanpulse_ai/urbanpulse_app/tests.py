from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from .models import CityData
from .services.stress_service import StressService

class StressServiceTest(TestCase):
    def setUp(self):
        CityData.objects.create(
            city_name="TestCity",
            population_density=5000,
            housing_units=100000,
            migration_rate=2.0,
            construction_rate=5.0
        )

    def test_calculate_stress_score(self):
        result = StressService.calculate_stress_score("TestCity")
        self.assertIsNotNone(result)
        self.assertIn('stress_score', result)
        self.assertIn('category', result)
        self.assertIn('explanation', result)

class APIStressTest(APITestCase):
    def setUp(self):
        CityData.objects.create(
            city_name="Mumbai",
            population_density=24300,
            housing_units=850000,
            migration_rate=2.5,
            construction_rate=8.5
        )

    def test_stress_score_api(self):
        response = self.client.get('/api/stress/Mumbai/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('stress_score', response.data)

    def test_stress_score_api_not_found(self):
        response = self.client.get('/api/stress/NonExistentCity/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

class DatasetAPITest(APITestCase):
    def test_dataset_list_api(self):
        response = self.client.get('/api/datasets/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('datasets', response.data)

    def test_dataset_summary_api(self):
        response = self.client.get('/api/dataset-summary/?dataset=district_census')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('columns', response.data)
        self.assertIn('rows', response.data)

    def test_visualize_api(self):
        payload = {
            'dataset': 'district_census',
            'x_field': 'District Name',
            'y_field': 'State Code',
            'chart_type': 'bar'
        }
        response = self.client.post('/api/visualize/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('chart_data', response.data)