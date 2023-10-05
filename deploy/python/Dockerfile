FROM node:16.15-alpine AS node

WORKDIR /app/testing-system-frontend

COPY testing_system/testing-system-frontend/package.json .
COPY testing_system/testing-system-frontend/package-lock.json .

RUN npm ci

COPY testing_system/testing-system-frontend/ .

RUN npm run build


FROM python:3.9

ENV PYTHONUNBUFFERED 1

WORKDIR /app/

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN chmod +x deploy/wait-for-it.sh

RUN python manage.py collectstatic --no-input


COPY --from=node /app/static/testing_system/testing-system-frontend/assets/js-bundle.js /app/static/testing_system/testing-system-frontend/assets/js-bundle.js
COPY --from=node /app/static/testing_system/testing-system-frontend/assets/ts-css.css /app/static/testing_system/testing-system-frontend/assets/ts-css.css


CMD python manage.py migrate && ./deploy/gunicorn_start.sh

