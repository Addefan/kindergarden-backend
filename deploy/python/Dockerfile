FROM node:16.15-alpine AS node_bootstrap

WORKDIR /app/testing_system/static/app

COPY testing_system/static/app/package.json .
COPY testing_system/static/app/package-lock.json .

RUN npm ci

COPY testing_system/static/app .

RUN npm run build

FROM node:16.15-alpine AS node_testing_system

WORKDIR /app/testing-system-frontend

COPY testing_system/testing-system-frontend/package.json .
COPY testing_system/testing-system-frontend/package-lock.json .

RUN npm ci

COPY testing_system/testing-system-frontend/ .

RUN npm run build

FROM node:16.15-alpine AS node_consultations_frontend

WORKDIR /app/consultations-frontend

COPY consultations/consultations-frontend/package.json .
COPY consultations/consultations-frontend/package-lock.json .

RUN npm ci

COPY consultations/consultations-frontend/ .

RUN npm run build

FROM python:3.10

ENV PYTHONUNBUFFERED 1

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

COPY --from=node_bootstrap /app/testing_system/static/app/dist /app/testing_system/static/app/dist
COPY --from=node_testing_system /app/static/testing_system/testing-system-frontend/assets/js-bundle.js /app/static/testing_system/testing-system-frontend/assets/js-bundle.js
COPY --from=node_testing_system /app/static/testing_system/testing-system-frontend/assets/ts-css.css /app/static/testing_system/testing-system-frontend/assets/ts-css.css
COPY --from=node_consultations_frontend /app/static/consultations/consultations-frontend/assets/js-bundle.js /app/static/consultations/consultations-frontend/assets/js-bundle.js
COPY --from=node_consultations_frontend /app/static/consultations/consultations-frontend/assets/ts-css.css /app/static/consultations/consultations-frontend/assets/ts-css.css

RUN python manage.py collectstatic --no-input

ENV PORT=8000


CMD uwsgi --ini deploy/python/uwsgi.ini --http-socket :$PORT --static-map /static=/app/static