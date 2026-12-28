#!/usr/bin/env bash
set -euo pipefail

# Install Python dependencies
pip install --no-cache-dir -r requirements.txt

# Run Django migrations (including pgvector extension)
python manage.py migrate

# Collect static files
python manage.py collectstatic --no-input

echo "Build completed successfully."