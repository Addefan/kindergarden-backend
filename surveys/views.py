import re

from django.conf import settings
from django.db.models import Prefetch
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.serializers import ExceptionSerializer
from surveys.gateways import testing_system_gateway
from surveys.models import Survey, SurveyResult
from surveys.serializers import SurveySerializer
from surveys.tasks import synchronize_surveys_task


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
                    settings.HASH_REGEX,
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
    def get(self, request, format=None):
        surveys = Survey.objects.filter(place='portrait')
        data = SurveySerializer(surveys, many=True).data
        with testing_system_gateway as testing_system:
            for survey in data:
                hash = re.search(
                    settings.HASH_REGEX,
                    survey.get('url')
                ).group(0)
                survey['info'] = testing_system.test_export(hash, user_id=request.user.id)
        return Response(data=data)


class PortraitSurveysByChildIdApiView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    @swagger_auto_schema(
        operation_description='Get all portrait surveys by child id',
        responses={
            200: openapi.Response('Successful response', SurveySerializer(many=True)),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def get(self, request, **kwargs):
        child_id = kwargs.get('child_id')

        survey_results = SurveyResult.objects.filter(child_id=child_id).prefetch_related('user_answers')
        surveys = Survey.objects.filter(id__in=[survey_result.survey_id for survey_result in survey_results])\
            .filter(place="portrait").prefetch_related(Prefetch('survey_results', queryset=survey_results))
        data = SurveySerializer(surveys, many=True).data

        return Response(data=data)


class SynchronizeSurveysApiView(APIView):
    permission_classes = (AllowAny, )

    @swagger_auto_schema(
        operation_description='Synchronize surveys',
        responses={
            200: openapi.Response('Successful response'),
            400: openapi.Response('Bad request response'),
        }
    )
    def get(self, request, **kwargs):
        synchronize_surveys_task()
        return Response(data={'status': 200})
