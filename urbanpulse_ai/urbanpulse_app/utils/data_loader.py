import json
import os
from ..models import CityData

def load_sample_data():
    """Load sample city data into MongoDB"""
    sample_data = [
        {
            "city_name": "Mumbai",
            "population_density": 24300,
            "housing_units": 850000,
            "migration_rate": 2.5,
            "construction_rate": 8.5
        },
        {
            "city_name": "Delhi",
            "population_density": 11320,
            "housing_units": 1200000,
            "migration_rate": 3.2,
            "construction_rate": 12.1
        },
        {
            "city_name": "Bangalore",
            "population_density": 8900,
            "housing_units": 950000,
            "migration_rate": 4.1,
            "construction_rate": 15.3
        },
        {
            "city_name": "Chennai",
            "population_density": 7800,
            "housing_units": 780000,
            "migration_rate": 1.8,
            "construction_rate": 6.7
        },
        {
            "city_name": "Pune",
            "population_density": 5200,
            "housing_units": 650000,
            "migration_rate": 5.2,
            "construction_rate": 18.9
        },
        {
            "city_name": "Kolkata",
            "population_density": 9800,
            "housing_units": 720000,
            "migration_rate": 0.9,
            "construction_rate": 4.2
        },
        {
            "city_name": "Ahmedabad",
            "population_density": 6700,
            "housing_units": 580000,
            "migration_rate": 2.8,
            "construction_rate": 9.8
        },
        {
            "city_name": "Hyderabad",
            "population_density": 8200,
            "housing_units": 680000,
            "migration_rate": 3.5,
            "construction_rate": 11.4
        }
    ]

    for data in sample_data:
        CityData.objects.get_or_create(
            city_name=data['city_name'],
            defaults=data
        )

    print(f"Loaded {len(sample_data)} sample cities into database")

def export_sample_data():
    """Export sample data to JSON file"""
    cities = CityData.objects.all()
    data = []
    for city in cities:
        data.append({
            "city_name": city.city_name,
            "population_density": city.population_density,
            "housing_units": city.housing_units,
            "migration_rate": city.migration_rate,
            "construction_rate": city.construction_rate,
            "timestamp": city.timestamp.isoformat()
        })

    with open('sample_data.json', 'w') as f:
        json.dump(data, f, indent=2)

    print("Sample data exported to sample_data.json")