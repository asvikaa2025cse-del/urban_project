import pandas as pd
import numpy as np
from ..models import CityData

def preprocess_city_data():
    """Preprocess and validate city data"""
    cities = CityData.objects.all()

    processed_data = []
    for city in cities:
        # Validate data ranges
        if city.population_density < 0 or city.population_density > 50000:
            print(f"Warning: Invalid population density for {city.city_name}")
            continue

        if city.housing_units < 0:
            print(f"Warning: Invalid housing units for {city.city_name}")
            continue

        if city.migration_rate < -10 or city.migration_rate > 20:
            print(f"Warning: Invalid migration rate for {city.city_name}")
            continue

        if city.construction_rate < 0 or city.construction_rate > 50:
            print(f"Warning: Invalid construction rate for {city.city_name}")
            continue

        processed_data.append({
            'city': city.city_name,
            'population_density': city.population_density,
            'housing_units': city.housing_units,
            'migration_rate': city.migration_rate,
            'construction_rate': city.construction_rate
        })

    return pd.DataFrame(processed_data)

def calculate_housing_ratio(df):
    """Calculate housing availability ratio"""
    # Assuming average city area of 1000 sq km for estimation
    estimated_area = 1000
    df['housing_ratio'] = df['housing_units'] / (df['population_density'] * estimated_area)
    return df

def normalize_features(df, features):
    """Normalize features to 0-1 scale"""
    for feature in features:
        if feature in df.columns:
            min_val = df[feature].min()
            max_val = df[feature].max()
            if max_val > min_val:
                df[f'{feature}_normalized'] = (df[feature] - min_val) / (max_val - min_val)
            else:
                df[f'{feature}_normalized'] = 0.5  # Default if all values are same
    return df