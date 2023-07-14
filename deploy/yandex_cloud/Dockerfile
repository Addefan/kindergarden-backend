FROM node:16.15-alpine AS node

WORKDIR /app/testing_system/static/app

COPY testing_system/static/app/package.json .
COPY testing_system/static/app/package-lock.json .
RUN npm ci

COPY testing_system/static/app .
RUN npm run build

FROM python:3.10

ENV PYTHONUNBUFFERED 1

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

COPY --from=node /app/testing_system/static/app/dist /app/testing_system/static/app/dist
RUN python manage.py collectstatic --no-input

ENV PORT=8000

CMD uwsgi --ini deploy/yandex_cloud/uwsgi.ini --http-socket :$PORT --static-map /static=/app/static