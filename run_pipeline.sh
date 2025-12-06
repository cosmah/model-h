#!/bin/bash

echo "=========================================="
echo "FOOTBALL PREDICTION ML PIPELINE"
echo "=========================================="
echo ""

# Activate virtual environment
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
fi

# Install/upgrade dependencies
echo ""
echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q pandas numpy scikit-learn joblib

# Step 1: Clean data
echo ""
echo "=========================================="
echo "STEP 1: Cleaning Data"
echo "=========================================="
python3 scripts/data_cleaner.py

# Step 2: Train model
echo ""
echo "=========================================="
echo "STEP 2: Training Model"
echo "=========================================="
python3 models/train_model.py

# Step 3: Test predictions
echo ""
echo "=========================================="
echo "STEP 3: Testing Predictions"
echo "=========================================="
python3 models/predict.py

echo ""
echo "=========================================="
echo "✅ PIPELINE COMPLETED!"
echo "=========================================="
echo ""
echo "You can now use the model to make predictions:"
echo "  python3 models/predict.py"
echo ""
