#!/bin/bash

echo "Starting LungDetect AI Backend..."
echo "================================"

cd backend

if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing/updating dependencies..."
pip install -q -r requirements.txt

echo ""
echo "Checking for trained model..."
if [ ! -f "models/lung_cancer_lstm_model.h5" ]; then
    echo "Model not found. Training model..."
    echo "(This may take 5-15 minutes depending on your system)"
    python train_model.py
else
    echo "Model found. Skipping training."
fi

echo ""
echo "Starting Flask API server..."
echo "Backend will be available at: http://localhost:5000"
echo "API endpoint: http://localhost:5000/api"
echo ""

python app.py
