import re
from collections import OrderedDict

from django.conf import settings
from django.db.models import Prefetch
from drf_excel.mixins import XLSXFileMixin
from drf_excel.renderers import XLSXRenderer
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.authentication import TokenAuthentication
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ReadOnlyModelViewSet

from core.serializers import ExceptionSerializer
from surveys.gateways import testing_system_gateway
from surveys.models import Survey, SurveyResult, UserAnswer
from surveys.serializers import SurveySerializer, SurveyResultExcelSerializer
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
        result = synchronize_surveys_task()
        if result:
            return Response(data={'status': 200})
        else:
            return Response(data={'status': 500})


class SurveyResultExcelView(XLSXFileMixin, ReadOnlyModelViewSet):
    serializer_class = SurveyResultExcelSerializer
    renderer_classes = (XLSXRenderer,)
    permission_classes = (AllowAny, )
    filename = 'my_export.xlsx'
    column_header = {
        'titles': [
            'Вопрос',
            'Выбранный вариант ответа',
            'Балл'
        ],
        'column_width': [50, 50, 10],
        'height': 15,
    }

    body = {
        'alignment': {
            'horizontal': 'center',
            'vertical': 'center',
            'wrapText': True,
            'shrink_to_fit': True,
        },
        'height': 15
    }

    def get_queryset(self):
        kwargs = self.request.parser_context['kwargs']
        child_id = kwargs.get('child_id')
        survey_result_id = kwargs.get('survey_result_id')

        queryset = UserAnswer.objects.select_related('survey_result').filter(survey_result__id=survey_result_id)\
            .filter(survey_result__child_id=child_id)

        queryset = list(queryset)
        queryset.append(UserAnswer(question='', user_answer=''))
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        data = serializer.data
        ordered_dict = OrderedDict(question='', user_answer='', point_value='')
        data.append(ordered_dict)
        data.append(ordered_dict)
        ordered_dict = OrderedDict(question='', user_answer=queryset[0].survey_result.interpretation_results,
                                   point_value=sum([user_answer.point_value for user_answer in queryset]))
        data.append(ordered_dict)
        return Response(data)
