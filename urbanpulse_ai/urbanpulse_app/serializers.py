from rest_framework import serializers
from .models import CityData, SimulationResult, AnomalyLog

class CityDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = CityData
        fields = '__all__'

class SimulationResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = SimulationResult
        fields = '__all__'

class AnomalyLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnomalyLog
        fields = '__all__'

# Custom serializers for API responses
class StressScoreSerializer(serializers.Serializer):
    city = serializers.CharField()
    stress_score = serializers.FloatField()
    category = serializers.CharField()
    explanation = serializers.CharField()
    chart_data = serializers.DictField()  # For Plotly

class SimulationSerializer(serializers.Serializer):
    city = serializers.CharField()
    population_change_percent = serializers.FloatField()
    housing_units_added = serializers.IntegerField()
    housing_shortage = serializers.IntegerField()
    infrastructure_cost = serializers.FloatField()
    forecast_data = serializers.DictField()
    chart_data = serializers.DictField()

class AnomalySerializer(serializers.Serializer):
    city = serializers.CharField()
    anomaly_type = serializers.CharField()
    anomaly_score = serializers.FloatField()
    narrative = serializers.CharField()

class ChatbotResponseSerializer(serializers.Serializer):
    query = serializers.CharField()
    response_type = serializers.CharField()  # stress, simulation, anomaly
    data = serializers.DictField()

class RankingSerializer(serializers.Serializer):
    city = serializers.CharField()
    stress_score = serializers.FloatField()
    category = serializers.CharField()

class ComparisonSerializer(serializers.Serializer):
    city1 = serializers.CharField()
    city2 = serializers.CharField()
    city1_score = serializers.FloatField()
    city2_score = serializers.FloatField()
    difference = serializers.FloatField()
    chart_data = serializers.DictField()