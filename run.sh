#!/bin/bash
set -e
echo "Installing dependencies..."
pip install -r requirements.txt > /dev/null 2>&1
echo "Running pipeline..."
python scripts/run.py