FROM python:3.9.0

ENV PYTHONUNBUFFERED 1

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN python manage.py collectstatic --no-input

ENV PORT=8000

CMD uwsgi --ini deploy/yandex_cloud/uwsgi.ini --http-socket :$PORT --static-map /static=/app/static