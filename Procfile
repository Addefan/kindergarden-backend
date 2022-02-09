web: gunicorn --preload --max-requests 1000 --max-requests-jitter 100 core.wsgi
worker: celery -A core worker -l INFO
release: python manage.py migrate