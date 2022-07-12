# Create your views here.
import re

from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.celery import debug_task
from core.serializers import ExceptionSerializer
from surveys.gateways import testing_system_gateway
from surveys.models import Survey, SurveyResult, UserAnswer
from surveys.serializers import SurveySerializer
from surveys.tasks import synchronize_surveys


class CommonSurveysApiView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    @swagger_auto_schema(
        operation_description='Get all common surveys',
        responses={
            200: openapi.Response('Successful response', SurveySerializer(many=True)),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def get(self, request, format=None):
        surveys = Survey.objects.filter(place='common')
        data = SurveySerializer(surveys, many=True).data
        with testing_system_gateway as testing_system:
            for survey in data:
                hash = re.search(
                    '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',
                    survey.get('url')
                ).group(0)
                survey['info'] = testing_system.test_export(hash, user_id=request.user.id)
        return Response(data=data)


class PortraitSurveysApiView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    @swagger_auto_schema(
        operation_description='Get all portrait surveys',
        responses={
            200: openapi.Response('Successful response', SurveySerializer(many=True)),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def get(self, request, **kwargs):
        child_id = kwargs.get('child_id')
        surveys = Survey.objects.filter(place='portrait')
        data = SurveySerializer(surveys, many=True).data
        with testing_system_gateway as testing_system:
            for survey in data:
                hash = re.search(
                    '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',
                    survey.get('url')
                ).group(0)
                survey['info'] = testing_system.test_export(hash, user_id=request.user.id, child_id=child_id)
        return Response(data=data)


class TestingSystemApiView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request, **kwargs):
        debug_task.delay()
        return Response([])
        # return synchronize_surveys()
