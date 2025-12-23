@echo off
echo Starting LungDetect AI Backend...
echo ================================

cd backend

if not exist "venv" (
    echo Creating Python virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing/updating dependencies...
pip install -q -r requirements.txt

echo.
echo Checking for trained model...
if not exist "models\lung_cancer_lstm_model.h5" (
    echo Model not found. Training model...
    echo (This may take 5-15 minutes depending on your system)
    python train_model.py
) else (
    echo Model found. Skipping training.
)

echo.
echo Starting Flask API server...
echo Backend will be available at: http://localhost:5000
echo API endpoint: http://localhost:5000/api
echo.

python app.py
pause
