release: python manage.py migrate
web: gunicorn --preload core.wsgi
worker: celery -A core worker -l INFO