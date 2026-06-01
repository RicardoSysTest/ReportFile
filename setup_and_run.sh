#!/bin/bash
echo "=== SW Qualification Test Report — Setup ==="
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser --noinput --username admin --email admin@example.com 2>/dev/null || true
echo "=== Starting server at http://127.0.0.1:8000 ==="
python manage.py runserver
