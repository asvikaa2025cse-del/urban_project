# UrbanPulse AI API Documentation

## Base URL
```
http://localhost:8000/api/
```

## Authentication
Currently no authentication required (for development).

## Response Format
All responses are in JSON format with appropriate HTTP status codes.

## Endpoints

### 1. Get Urban Stress Score
**GET** `/stress/{city}/`

Calculate the urban stress score for a specific city.

#### Parameters
- `city` (path): City name (case-insensitive)

#### Response
```json
{
  "city": "Mumbai",
  "stress_score": 78.5,
  "category": "Critical",
  "explanation": "Mumbai has a stress score of 78.5. The city is under significant stress requiring immediate intervention.",
  "chart_data": {
    "data": [...],
    "layout": {...}
  }
}
```

#### Error Responses
- `404`: City not found

### 2. Run What-If Simulation
**POST** `/simulate/`

Run a simulation to predict housing shortage and infrastructure costs.

#### Request Body
```json
{
  "city": "Pune",
  "population_change_percent": 25.0,
  "housing_units_added": 50000
}
```

#### Response
```json
{
  "city": "Pune",
  "population_change_percent": 25.0,
  "housing_units_added": 50000,
  "housing_shortage": 125000,
  "infrastructure_cost": 75.0,
  "forecast_data": {
    "years": [2024, 2025, 2026, 2027, 2028],
    "population_forecast": [2500000, 2650000, 2800000, 2950000, 3100000],
    "lower_bound": [...],
    "upper_bound": [...]
  },
  "chart_data": {...}
}
```

#### Error Responses
- `400`: Missing or invalid parameters
- `404`: City not found

### 3. Detect Anomalies
**GET** `/anomalies/`

Detect anomalies in urban data using multiple algorithms.

#### Response
```json
[
  {
    "city": "Mumbai",
    "anomaly_type": "zscore",
    "anomaly_score": 3.2,
    "narrative": "🚨 Mumbai: Extremely high population density of 24300 people/sq km"
  }
]
```

### 4. Chatbot Query
**POST** `/chat/`

Process natural language queries about urban data.

#### Request Body
```json
{
  "query": "Stress score for Mumbai"
}
```

#### Response
```json
{
  "query": "Stress score for Mumbai",
  "response_type": "stress",
  "data": {
    "city": "Mumbai",
    "stress_score": 78.5,
    "category": "Critical",
    "explanation": "...",
    "chart_data": {...}
  }
}
```

#### Supported Query Types
- "Stress score for [city]"
- "What if [city] grows [percentage]%?"
- "Any anomalies?"

### 5. Top Stressed Cities
**GET** `/top-stressed-cities/`

Get ranking of cities by stress score.

#### Response
```json
[
  {
    "city": "Mumbai",
    "stress_score": 78.5,
    "category": "Critical"
  }
]
```

### 6. Compare Cities
**GET** `/compare/?city1={city1}&city2={city2}`

Compare stress scores between two cities.

#### Query Parameters
- `city1`: First city name
- `city2`: Second city name

#### Response
```json
{
  "city1": "Mumbai",
  "city2": "Delhi",
  "city1_score": 78.5,
  "city2_score": 65.2,
  "difference": 13.3,
  "chart_data": {...}
}
```

## Error Handling

All endpoints return appropriate HTTP status codes:
- `200`: Success
- `201`: Created (for simulations)
- `400`: Bad Request (invalid parameters)
- `404`: Not Found (city not found)
- `500`: Internal Server Error

Error responses include an `error` field with description.

## Data Types

- Stress scores: 0-100 (higher = more stressed)
- Percentages: Float values
- Housing units: Integers
- Costs: Float (in crores INR)
- Population: Integers

## Rate Limiting

Not implemented (for development).

## Versioning

API version not included in URLs (v1 assumed).