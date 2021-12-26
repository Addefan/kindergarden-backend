import json
import logging

from django.views.decorators.csrf import csrf_exempt
from rest_framework.response import Response

from yandexforms.models import JsonAnswerModel

logger = logging.getLogger(__name__)

@csrf_exempt
def log_request(request):
    JsonAnswerModel.objects.create(json_string=json.dumps(request.POST))
    return Response(status=200)
