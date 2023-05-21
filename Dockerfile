FROM python:3.8
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /archi/kgarden/backend
COPY requirements.txt .
COPY example.txt .env
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8001