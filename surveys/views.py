import re

from django.conf import settings
from django.db.models import Prefetch, Subquery, OuterRef, Q
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from core.serializers import ExceptionSerializer
from surveys.gateways import testing_system_gateway
from surveys.models import Survey, SurveyResult
from surveys.serializers import SurveySerializer, SurveySpecialSerializer
from surveys.services import survey_results_by_dates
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
            200: openapi.Response('Successful response', SurveySpecialSerializer(many=True)),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def get(self, request, **kwargs):
        amount = 3
        child_id = kwargs.get('child_id')

        subquery = Subquery(SurveyResult.objects.filter(child_id=child_id)
                            .filter(Q(child_id=OuterRef("child_id")))
                            .prefetch_related("user_answers").values_list("child_id", flat=True))

        survey_results = SurveyResult.objects.filter(child_id__in=subquery)
        surveys = Survey.objects.filter(place="portrait").prefetch_related(
            Prefetch("survey_results", queryset=survey_results)
        )

        data = list()
        for survey in surveys:
            all_objects = survey.survey_results.all()
            results_one = survey_results_by_dates(all_objects)
            data.append(SurveySpecialSerializer(survey, results=results_one).data)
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
