from django.db import IntegrityError
from rest_framework import status
from rest_framework.views import Response, exception_handler

from core.defaults.exceptions import DateParseException


def ExceptionHandler(exc, context):
    response = exception_handler(exc, context)

    if isinstance(exc, IntegrityError) and not response:
        response = Response(
            {
                'message': f'Got integrity error conflict with data received.',
                'detail': f"{exc.__class__.__name__}: {exc}",
            },
            status=status.HTTP_409_CONFLICT
        )

    if isinstance(exc, DateParseException) and not response:
        response = Response(
            {
                "message": f"Couldn't parse format",
                "detail": f"{exc.__class__.__name__}: {exc.msg}"
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    return response
