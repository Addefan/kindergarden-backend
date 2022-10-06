FROM python:3.9

ENV PYTHONUNBUFFERED 1

WORKDIR /app/

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
#RUN chmod +x deploy/wait-for-it.sh

RUN echo "$SURVEYS_HOST"

RUN python manage.py collectstatic --no-input


CMD python manage.py migrate && ./deploy/gunicorn_start.sh
