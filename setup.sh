#!/bin/bash

echo "Setting up Football Data Scraper..."

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -q requests beautifulsoup4 lxml

echo "Setup complete! Virtual environment activated."
echo ""
echo "To run the scraper:"
echo "  python advanced_scraper.py"
echo ""
echo "To export data:"
echo "  python query_data.py"
