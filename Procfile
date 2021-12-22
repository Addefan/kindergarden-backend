web: gunicorn --preload core.wsgi
worker: celery -A core worker -l INFO
release: python manage.py migrate && flake8 . --ignore=E501