# UrbanPulse AI - Ask, Simulate, and Discover Urban India's Future

A Django-based REST API for urban stress analysis, what-if simulations, and anomaly detection in Indian cities.

## Features

- **Urban Stress Score Engine**: Calculate stress scores for cities based on population density, housing availability, migration, and construction rates
- **What-If Simulation Engine**: Predict housing shortages and infrastructure costs with 5-year forecasts
- **Anomaly Detection**: Identify unusual urban patterns using Z-score, IQR, and Isolation Forest algorithms
- **Chatbot API**: Natural language interface for querying urban data
- **Visualization**: Plotly-compatible JSON responses for frontend rendering

## Tech Stack

- **Backend**: Django 4.2 + Django REST Framework
- **Database**: MongoDB with Djongo ORM
- **Data Processing**: Pandas, NumPy
- **ML/AI**: Scikit-learn, Prophet
- **Visualization**: Plotly

## Quick Start

### Prerequisites

- Python 3.8+
- MongoDB 4.0+
- pip

#### MongoDB Setup

1. **Install MongoDB**:
   - Download from [mongodb.com](https://www.mongodb.com/try/download/community)
   - Or use Docker: `docker run -d -p 27017:27017 --name mongodb mongo:latest`

2. **Start MongoDB service**:
   - Windows: Start MongoDB service from Services panel
   - Or run: `mongod` (if installed locally)

3. **Verify connection**:
   ```bash
   mongo --eval "db.stats()"
   ```

### Login Credentials

- **Username**: admin
- **Password**: admin123

### Option 1: Automated Setup (Windows)

1. **Run setup script**:
   ```bash
   setup.bat
   ```
   This will automatically:
   - Create virtual environment
   - Install all dependencies
   - Set up environment file
   - Run Django checks and migrations
   - Load sample data
   - Create admin user

2. **Start the server**:
   ```bash
   run_server.bat
   ```

3. **Access the application**:
   - Open http://127.0.0.1:8000/
   - Login with admin/admin123
   - Access the dashboard

### Option 2: Manual Setup

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   ```

2. **Activate and install dependencies**:
   ```bash
   venv\Scripts\activate  # On Windows
   pip install -r requirements.txt
   ```

3. **Environment setup**:
   ```bash
   cp .env.example .env
   # Edit .env with your MongoDB credentials
   ```

4. **Database setup**:
   - Ensure MongoDB is running
   - Run migrations: `python manage.py migrate`

5. **Create admin user**:
   ```bash
   python manage.py createsuperuser --username admin --email admin@example.com
   # Set password when prompted (or use admin123)
   ```

6. **Load sample data**:
   ```bash
   python manage.py shell -c "from urbanpulse_app.utils.data_loader import load_sample_data; load_sample_data()"
   ```

7. **Start server**:
   ```bash
   python manage.py runserver
   ```

## API Endpoints

### Core APIs

- `GET /api/stress/<city>/` - Get urban stress score for a city
- `POST /api/simulate/` - Run what-if simulation
- `GET /api/anomalies/` - Detect and list anomalies
- `POST /api/chat/` - Natural language queries

### Bonus APIs

- `GET /api/top-stressed-cities/` - Ranking of most stressed cities
- `GET /api/compare/?city1=X&city2=Y` - Compare two cities
- `GET /api/datasets/` - List available CSV datasets
- `GET /api/dataset-summary/?dataset=<dataset_key>` - Preview a CSV dataset and metadata
- `POST /api/visualize/` - Generate Plotly JSON chart data for a CSV dataset

### Example Requests

#### Stress Score
```bash
curl http://localhost:8000/api/stress/Mumbai/
```

#### Simulation
```bash
curl -X POST http://localhost:8000/api/simulate/ \
  -H "Content-Type: application/json" \
  -d '{
    "city": "Pune",
    "population_change_percent": 25,
    "housing_units_added": 50000
  }'
```

#### Dataset Summary
```bash
curl http://localhost:8000/api/dataset-summary/?dataset=housing_hlpca
```

#### Visualize a CSV Dataset
```bash
curl -X POST http://localhost:8000/api/visualize/ \
  -H "Content-Type: application/json" \
  -d '{
    "dataset": "district_census",
    "x_field": "District Name",
    "y_field": "Population",
    "chart_type": "bar"
  }'
```

#### Chatbot
```bash
curl -X POST http://localhost:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"query": "Stress score for Mumbai"}'
```

## Data Models

### City Data
- city_name: String
- population_density: Float (people/sq km)
- housing_units: Integer
- migration_rate: Float (%)
- construction_rate: Float (%)

### Simulation Results
- city: String
- population_change_percent: Float
- housing_shortage: Integer
- infrastructure_cost: Float
- forecast_data: JSON

### Anomaly Logs
- city: String
- anomaly_type: String (zscore/iqr/isolation_forest)
- anomaly_score: Float
- narrative: String

## Development

### Running Tests
```bash
python manage.py test
```

### Loading Data
```bash
python manage.py shell
>>> from urbanpulse_app.utils.data_loader import load_sample_data
>>> load_sample_data()
```

### Exporting Data
```bash
python manage.py shell
>>> from urbanpulse_app.utils.data_loader import export_sample_data
>>> export_sample_data()
```

## Deployment

1. Set `DEBUG=False` in `.env`
2. Configure production MongoDB
3. Use gunicorn for WSGI server
4. Set up proper logging and monitoring

## License

MIT License