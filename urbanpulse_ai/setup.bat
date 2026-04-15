@echo off
echo Setting up UrbanPulse AI Django Application...

REM Create virtual environment
python -m venv venv
if %errorlevel% neq 0 (
    echo Failed to create virtual environment
    pause
    exit /b 1
)

REM Activate virtual environment and install requirements
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo Failed to activate virtual environment
    pause
    exit /b 1
)

echo Upgrading pip build tools...
python -m pip install --upgrade pip setuptools wheel
if %errorlevel% neq 0 (
    echo Failed to upgrade pip build tools
    pause
    exit /b 1
)

echo Installing Python packages...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Failed to install requirements
    pause
    exit /b 1
)

REM Copy environment file
if not exist .env (
    copy .env.example .env
    echo .env file created. Please edit it with your MongoDB credentials.
)

REM Run Django checks
echo Running Django system checks...
python manage.py check
if %errorlevel% neq 0 (
    echo Django check failed. Please ensure MongoDB is running and .env is configured.
    pause
    exit /b 1
)

REM Run migrations
echo Running database migrations...
python manage.py migrate
if %errorlevel% neq 0 (
    echo Migration failed. Please check MongoDB connection.
    pause
    exit /b 1
)

REM Load sample data
echo Loading sample data...
python manage.py shell -c "from urbanpulse_app.utils.data_loader import load_sample_data; load_sample_data()"

echo.
echo Setup complete! You can now run the server with:
echo python manage.py runserver
echo.
echo API will be available at: http://localhost:8000/api/
echo.
pause