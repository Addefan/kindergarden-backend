#!/bin/bash
gunicorn --preload --max-requests 1000 --max-requests-jitter 100 --bind 0.0.0.0:5000 core.wsgi
