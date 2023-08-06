FROM node:16.15-alpine AS node

WORKDIR /app/testing-system-frontend

COPY testing_system/testing-system-frontend/package.json .
COPY testing_system/testing-system-frontend/package-lock.json .

RUN npm ci

COPY testing_system/testing-system-frontend/ .

RUN npm run build

FROM python:3.9.0

ENV PYTHONUNBUFFERED 1

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN python manage.py collectstatic --no-input

ENV PORT=8000

COPY --from=node /app/testing-system-frontend/dist/assets/js-bundle.js /app/static/testing_system/js/js-bundle.js
COPY --from=node /app/testing-system-frontend/dist/assets/ts-css.css /app/static/testing_system/css/ts-css.css

CMD uwsgi --ini deploy/yandex_cloud/uwsgi.ini --http-socket :$PORT --static-map /static=/app/static