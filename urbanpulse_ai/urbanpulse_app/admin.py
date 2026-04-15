from django.contrib import admin
from .models import CityData, SimulationResult, AnomalyLog

@admin.register(CityData)
class CityDataAdmin(admin.ModelAdmin):
    list_display = ['city_name', 'population_density', 'housing_units', 'migration_rate', 'construction_rate']
    search_fields = ['city_name']

@admin.register(SimulationResult)
class SimulationResultAdmin(admin.ModelAdmin):
    list_display = ['city', 'population_change_percent', 'housing_shortage', 'infrastructure_cost']
    list_filter = ['timestamp']

@admin.register(AnomalyLog)
class AnomalyLogAdmin(admin.ModelAdmin):
    list_display = ['city', 'anomaly_type', 'anomaly_score', 'timestamp']
    list_filter = ['anomaly_type', 'timestamp']