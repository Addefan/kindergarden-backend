"""
WSGI config for core project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/3.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")

application = get_wsgi_application()


# https://habr.com/ru/post/345856/
def make_init_request():
    from django.conf import settings
    from django.test import RequestFactory

    f = RequestFactory()
    request = f.request(
        **{
            "wsgi.url_scheme": "http",
            "HTTP_HOST": settings.BACKEND_HOST,
            "QUERY_STRING": "",
            "REQUEST_METHOD": "GET",
            "PATH_INFO": "/api/v1/status/",
            "SERVER_PORT": "80",
        }
    )

    def start_response(*args):
        pass

    application(request.environ, start_response)


def close_network_connections():
    from django import db

    for conn in db.connections:
        db.connections[conn].close()


if os.environ.get("WSGI_FULL_INIT"):
    make_init_request()
    # in case wsgi module preloaded in master process (i.e. `gunicorn --preload`)
    if os.environ.get("WSGI_FULL_INIT_CLOSE_CONNECTIONS"):
        close_network_connections()
