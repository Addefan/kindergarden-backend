import json
import logging

from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.response import Response

from yandexforms.models import JsonAnswerModel

logger = logging.getLogger(__name__)

@csrf_exempt
def log_request(request):
    JsonAnswerModel.objects.create(json_string=request.body.decode('utf-8'))
    return HttpResponse(status=200)
