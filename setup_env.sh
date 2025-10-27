#!/bin/bash
# Setup script for cold car starter

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

echo "Virtual environment created and dependencies installed."
echo "To activate: source venv/bin/activate"
