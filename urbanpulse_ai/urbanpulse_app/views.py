from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.views.generic import TemplateView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
import re
from .models import CityData, SimulationResult, AnomalyLog
from .serializers import (
    StressScoreSerializer, SimulationSerializer, AnomalySerializer,
    ChatbotResponseSerializer, RankingSerializer, ComparisonSerializer
)
from .services.stress_service import StressService
from .services.simulation_service import SimulationService
from .services.anomaly_service import AnomalyService
from .services.csv_service import CsvService
from .services.visualization_service import VisualizationService

class StressScoreView(APIView):
    def get(self, request, city):
        result = StressService.calculate_stress_score(city)
        if result is None:
            return Response(
                {"error": f"City '{city}' not found in database"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = StressScoreSerializer(result)
        return Response(serializer.data)

class SimulationView(APIView):
    def post(self, request):
        city = request.data.get('city')
        population_change = request.data.get('population_change_percent')
        housing_added = request.data.get('housing_units_added')

        if not all([city, population_change is not None, housing_added is not None]):
            return Response(
                {"error": "Missing required fields: city, population_change_percent, housing_units_added"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            population_change = float(population_change)
            housing_added = int(housing_added)
        except (ValueError, TypeError):
            return Response(
                {"error": "Invalid data types for population_change_percent or housing_units_added"},
                status=status.HTTP_400_BAD_REQUEST
            )

        result = SimulationService.run_simulation(city, population_change, housing_added)
        if result is None:
            return Response(
                {"error": f"City '{city}' not found in database"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = SimulationSerializer(result)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class AnomalyView(APIView):
    def get(self, request):
        anomalies = AnomalyService.detect_anomalies()
        serializer = AnomalySerializer(anomalies, many=True)
        return Response(serializer.data)

class DatasetListView(APIView):
    def get(self, request):
        datasets = CsvService.list_datasets()
        return Response({'datasets': datasets})

class DatasetSummaryView(APIView):
    def get(self, request):
        dataset_key = request.query_params.get('dataset')
        if not dataset_key:
            return Response(
                {'error': 'dataset query parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            summary = CsvService.summarize_dataset(dataset_key)
        except (ValueError, FileNotFoundError) as exc:
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(summary)

class DatasetFieldsView(APIView):
    def get(self, request):
        dataset_key = request.query_params.get('dataset')
        if not dataset_key:
            return Response(
                {'error': 'dataset query parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            fields = CsvService.get_dataset_fields(dataset_key)
        except (ValueError, FileNotFoundError) as exc:
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(fields)

class VisualizationView(APIView):
    def post(self, request):
        dataset_key = request.data.get('dataset')
        x_field = request.data.get('x_field')
        y_field = request.data.get('y_field')
        chart_type = request.data.get('chart_type', 'bar')
        max_rows = request.data.get('max_rows')
        filters = request.data.get('filters')

        if not dataset_key:
            return Response(
                {'error': 'dataset is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            if max_rows is not None:
                max_rows = int(max_rows)
            chart = CsvService.generate_chart(
                dataset_key,
                x_field=x_field or None,
                y_field=y_field or None,
                chart_type=chart_type,
                max_rows=max_rows or 2000,
                filters=filters or None
            )
        except (ValueError, FileNotFoundError) as exc:
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(chart)

class ChatbotView(APIView):
    def post(self, request):
        query = request.data.get('query', '').strip()
        if not query:
            return Response(
                {"error": "Query is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Parse natural language query
        response_data = self._parse_query(query)
        serializer = ChatbotResponseSerializer({
            'query': query,
            'response_type': response_data['type'],
            'data': response_data['data']
        })
        return Response(serializer.data)

    def _parse_query(self, query):
        query_lower = query.lower()

        # Stress score queries
        stress_patterns = [
            r'stress(?:\s+score)?(?:\s+for)?\s+(\w+)',
            r'how stressed is (\w+)',
            r'urban stress in (\w+)'
        ]
        for pattern in stress_patterns:
            match = re.search(pattern, query_lower)
            if match:
                city = match.group(1).title()
                result = StressService.calculate_stress_score(city)
                if result:
                    return {'type': 'stress', 'data': result}
                else:
                    return {'type': 'error', 'data': {'error': f"City '{city}' not found"}}

        # Simulation queries
        sim_patterns = [
            r'what if (\w+) grows? (\d+)%',
            r'simulate (\w+) (\d+)% growth',
            r'if (\w+) increases by (\d+)%'
        ]
        for pattern in sim_patterns:
            match = re.search(pattern, query_lower)
            if match:
                city = match.group(1).title()
                growth = float(match.group(2))
                result = SimulationService.run_simulation(city, growth, 0)  # Default housing added
                if result:
                    return {'type': 'simulation', 'data': result}
                else:
                    return {'type': 'error', 'data': {'error': f"City '{city}' not found"}}

        # Anomaly queries
        if any(word in query_lower for word in ['anomaly', 'anomalies', 'unusual', 'abnormal']):
            anomalies = AnomalyService.detect_anomalies()
            return {'type': 'anomaly', 'data': {'anomalies': anomalies}}

        # Dataset visualization queries
        if any(word in query_lower for word in ['visualize', 'plot', 'chart', 'show', 'compare']) and any(word in query_lower for word in ['housing', 'district', 'census', 'hlpca']):
            viz = CsvService.infer_visualization(query)
            return {
                'type': 'visualization',
                'data': {
                    'query': query,
                    'chart_data': viz.get('chart_data'),
                    'dataset': viz.get('dataset'),
                    'x_field': viz.get('x_field'),
                    'y_field': viz.get('y_field'),
                    'message': viz.get('message', 'Visualization query processed.')
                }
            }

        # Default response
        return {'type': 'unknown', 'data': {'message': 'I can help with stress scores, simulations, anomaly detection, and CSV visualizations. Try asking about a dataset chart or city stress score.'}}

class TopStressedCitiesView(APIView):
    def get(self, request):
        chart_type = request.query_params.get('chart_type', 'bar')
        cities = CityData.objects.all()
        stress_scores = []

        for city in cities:
            result = StressService.calculate_stress_score(city.city_name)
            if result:
                stress_scores.append(result)

        # Sort by stress score descending
        stress_scores.sort(key=lambda x: x['stress_score'], reverse=True)

        # Prepare data for charts
        top_cities = stress_scores[:10]
        city_names = [item['city'] for item in top_cities]
        scores = [item['stress_score'] for item in top_cities]

        if chart_type == 'pie':
            chart_data = VisualizationService.create_pie_chart(
                dict(zip(city_names, scores)),
                "Top 10 Stressed Cities Distribution"
            )
        else:
            chart_data = VisualizationService.create_bar_chart(
                dict(zip(city_names, scores)),
                "Top 10 Stressed Cities",
                "City",
                "Stress Score"
            )

        response_data = {
            'cities': top_cities,
            'chart_data': chart_data,
            'chart_type': chart_type
        }

        serializer = RankingSerializer(top_cities, many=True)
        response_data['rankings'] = serializer.data
        return Response(response_data)

class CompareCitiesView(APIView):
    def get(self, request):
        city1 = request.query_params.get('city1')
        city2 = request.query_params.get('city2')
        chart_type = request.query_params.get('chart_type', 'bar')

        if not city1 or not city2:
            return Response(
                {"error": "Both city1 and city2 parameters are required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        result1 = StressService.calculate_stress_score(city1)
        result2 = StressService.calculate_stress_score(city2)

        if not result1 or not result2:
            return Response(
                {"error": "One or both cities not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        comparison_data = {
            city1: result1['stress_score'],
            city2: result2['stress_score']
        }

        if chart_type == 'pie':
            chart_data = VisualizationService.create_pie_chart(
                comparison_data,
                f"Stress Score Comparison: {city1} vs {city2}"
            )
        else:
            chart_data = VisualizationService.create_bar_chart(
                comparison_data,
                f"Stress Score Comparison: {city1} vs {city2}",
                "City",
                "Stress Score"
            )

        comparison = {
            'city1': city1,
            'city2': city2,
            'city1_score': result1['stress_score'],
            'city2_score': result2['stress_score'],
            'difference': abs(result1['stress_score'] - result2['stress_score']),
            'chart_data': chart_data,
            'chart_type': chart_type
        }

        serializer = ComparisonSerializer(comparison)
        return Response(serializer.data)

class DashboardView(TemplateView):
    template_name = 'urbanpulse_app/index.html'

    @method_decorator(login_required)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)