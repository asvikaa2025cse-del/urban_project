import numpy as np
import pandas as pd
from prophet import Prophet
import plotly.graph_objects as go
from ..models import CityData, SimulationResult

class SimulationService:
    @staticmethod
    def run_simulation(city_name, population_change_percent, housing_units_added):
        try:
            city_data = CityData.objects.get(city_name__iexact=city_name)
        except CityData.DoesNotExist:
            return None

        # Current metrics
        current_population = city_data.population_density * 1000  # Estimate based on density
        current_housing = city_data.housing_units

        # Projected population
        projected_population = current_population * (1 + population_change_percent / 100)

        # Housing shortage calculation
        housing_needed = projected_population * 0.3  # Assuming 30% housing requirement
        total_housing = current_housing + housing_units_added
        housing_shortage = max(0, housing_needed - total_housing)

        # Infrastructure cost estimation (simplified)
        # Cost per housing unit: ₹50 lakhs, plus infrastructure multiplier
        base_cost = housing_units_added * 0.5  # 50 lakhs per unit
        infrastructure_cost = base_cost * 1.5  # Additional infrastructure costs

        # 5-year forecast using Prophet
        forecast_data = SimulationService._generate_forecast(city_data, population_change_percent)

        # Save simulation result
        simulation = SimulationResult.objects.create(
            city=city_name,
            population_change_percent=population_change_percent,
            housing_units_added=housing_units_added,
            housing_shortage=int(housing_shortage),
            infrastructure_cost=round(infrastructure_cost, 2),
            forecast_data=forecast_data
        )

        # Generate chart data
        chart_data = SimulationService._create_simulation_chart(forecast_data, city_name)

        return {
            'city': city_name,
            'population_change_percent': population_change_percent,
            'housing_units_added': housing_units_added,
            'housing_shortage': int(housing_shortage),
            'infrastructure_cost': round(infrastructure_cost, 2),
            'forecast_data': forecast_data,
            'chart_data': chart_data
        }

    @staticmethod
    def _generate_forecast(city_data, population_change_percent):
        # Create historical data (simulated for demo)
        dates = pd.date_range(start='2020-01-01', end='2024-01-01', freq='YS')
        base_population = city_data.population_density * 1000
        historical_population = [base_population * (1 + 0.05 * i) for i in range(len(dates))]

        df = pd.DataFrame({
            'ds': dates,
            'y': historical_population
        })

        # Fit Prophet model
        model = Prophet(yearly_seasonality=True)
        model.fit(df)

        # Forecast 5 years
        future = model.make_future_dataframe(periods=5, freq='YS')
        forecast = model.predict(future)

        return {
            'years': forecast['ds'].dt.year.tolist(),
            'population_forecast': [round(x, 0) for x in forecast['yhat'].tolist()],
            'lower_bound': [round(x, 0) for x in forecast['yhat_lower'].tolist()],
            'upper_bound': [round(x, 0) for x in forecast['yhat_upper'].tolist()]
        }

    @staticmethod
    def _create_simulation_chart(forecast_data, city_name):
        years = forecast_data['years']
        population = forecast_data['population_forecast']
        lower = forecast_data['lower_bound']
        upper = forecast_data['upper_bound']

        fig = go.Figure()

        # Forecast line
        fig.add_trace(go.Scatter(
            x=years,
            y=population,
            mode='lines+markers',
            name='Forecast',
            line=dict(color='blue')
        ))

        # Confidence interval
        fig.add_trace(go.Scatter(
            x=years + years[::-1],
            y=upper + lower[::-1],
            fill='toself',
            fillcolor='rgba(0,100,200,0.2)',
            line=dict(color='rgba(255,255,255,0)'),
            name='Confidence Interval'
        ))

        fig.update_layout(
            title=f"Population Forecast for {city_name}",
            xaxis_title="Year",
            yaxis_title="Population",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )

        return fig.to_dict()