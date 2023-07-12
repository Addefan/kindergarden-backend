from http import HTTPStatus

from django.http import HttpResponse
from django.utils.translation import gettext as _


class Http401(HttpResponse):
    def __init__(self):
        super().__init__(_('401 Unauthorized'), status=HTTPStatus.UNAUTHORIZED)
