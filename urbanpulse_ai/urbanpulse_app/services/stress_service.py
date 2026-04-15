import numpy as np
import plotly.graph_objects as go
from ..models import CityData

class StressService:
    @staticmethod
    def calculate_stress_score(city_name):
        try:
            city_data = CityData.objects.get(city_name__iexact=city_name)
        except CityData.DoesNotExist:
            return None

        # Weights for stress calculation
        weights = {
            'population_density': 0.3,
            'housing_availability_ratio': 0.4,  # Calculated as housing_units / population_density
            'construction_growth_rate': 0.15,
            'migration_rate': 0.15
        }

        # Calculate housing availability ratio (normalized)
        housing_ratio = city_data.housing_units / (city_data.population_density * 1000)  # Assuming 1000 sq km area estimate

        # Normalize values (0-1 scale, higher is more stressful)
        normalized_values = {
            'population_density': min(city_data.population_density / 10000, 1),  # Cap at 10k
            'housing_availability_ratio': max(0, 1 - housing_ratio),  # Lower ratio = higher stress
            'construction_growth_rate': min(city_data.construction_rate / 20, 1),  # Cap at 20%
            'migration_rate': min(city_data.migration_rate / 10, 1)  # Cap at 10%
        }

        # Calculate weighted stress score
        stress_score = sum(normalized_values[key] * weight for key, weight in weights.items()) * 100

        # Determine category
        if stress_score < 30:
            category = "Healthy"
        elif stress_score < 70:
            category = "Moderate"
        else:
            category = "Critical"

        # Generate explanation
        explanation = f"{city_name} has a stress score of {stress_score:.1f}. "
        if category == "Healthy":
            explanation += "The city shows balanced urban development with adequate housing and moderate growth."
        elif category == "Moderate":
            explanation += "The city is experiencing some pressure but remains manageable with proper planning."
        else:
            explanation += "The city is under significant stress requiring immediate intervention."

        # Generate chart data
        chart_data = {
            'data': [
                {
                    'type': 'indicator',
                    'mode': 'gauge+number',
                    'value': stress_score,
                    'title': {'text': f"Urban Stress Score - {city_name}"},
                    'gauge': {
                        'axis': {'range': [0, 100]},
                        'bar': {'color': "darkblue"},
                        'steps': [
                            {'range': [0, 30], 'color': "lightgreen"},
                            {'range': [30, 70], 'color': "yellow"},
                            {'range': [70, 100], 'color': "red"}
                        ]
                    }
                }
            ],
            'layout': {
                'paper_bgcolor': 'rgba(0,0,0,0)',
                'plot_bgcolor': 'rgba(0,0,0,0)'
            }
        }

        return {
            'city': city_name,
            'stress_score': round(stress_score, 1),
            'category': category,
            'explanation': explanation,
            'chart_data': chart_data
        }