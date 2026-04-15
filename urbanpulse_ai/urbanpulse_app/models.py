from django.db import models
from djongo import models as djongo_models

class CityData(djongo_models.Model):
    city_name = models.CharField(max_length=100, unique=True)
    population_density = models.FloatField()  # people per sq km
    housing_units = models.IntegerField()
    migration_rate = models.FloatField()  # percentage
    construction_rate = models.FloatField()  # percentage
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cities_data'

    def __str__(self):
        return self.city_name

class SimulationResult(djongo_models.Model):
    city = models.CharField(max_length=100)
    population_change_percent = models.FloatField()
    housing_units_added = models.IntegerField()
    housing_shortage = models.IntegerField()
    infrastructure_cost = models.FloatField()  # in crores
    forecast_data = djongo_models.JSONField()  # 5-year forecast
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'simulation_results'

    def __str__(self):
        return f"Simulation for {self.city}"

class AnomalyLog(djongo_models.Model):
    city = models.CharField(max_length=100)
    anomaly_type = models.CharField(max_length=50)  # zscore, iqr, isolation_forest
    anomaly_score = models.FloatField()
    narrative = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'anomaly_logs'

    def __str__(self):
        return f"Anomaly in {self.city}: {self.narrative}"