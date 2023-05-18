import re
from collections import OrderedDict

from django.conf import settings
from drf_excel.mixins import XLSXFileMixin
from drf_excel.renderers import XLSXRenderer
from django.db.models import Prefetch, Subquery, OuterRef, Q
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
from surveys.serializers import SurveySerializer, SurveyResultExcelSerializer, SurveySpecialSerializer, \
    FilteredSurveySerializer, OneSurveyResultSerializer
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


class SurveysApiView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    serializer_class = FilteredSurveySerializer

    @swagger_auto_schema(
        operation_description='Get survey by id',
        responses={
            200: openapi.Response('Successful response', FilteredSurveySerializer(many=True)),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def get(self, request, *args, **kwargs):
        survey_id = self.kwargs["survey_id"]
        child_id = self.kwargs["child_id"]
        if id is None:
            surveys = Survey.objects
            # surveys = Survey.objects.prefetch_related("survey_results").filter(survey_results__child_id=child_id)
            serializer = FilteredSurveySerializer(surveys, many=True, context={'child_id': child_id})
            Response(serializer.data)

        # survey_object = Survey.objects.get(id=survey_id)
        survey_object = Survey.objects.prefetch_related("survey_results").get(id=survey_id)
        serializer = FilteredSurveySerializer(survey_object, context={'child_id': child_id})

        return Response(serializer.data)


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


class SurveyResultsAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    serializer_class = SurveySerializer(many=True)

    @swagger_auto_schema(
        operation_description='Get survey results by child_id',
        responses={
            200: openapi.Response('Successful response', OneSurveyResultSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def get(self, request, *args, **kwargs):
        child_id = self.kwargs["child_id"]

        survey_object = SurveyResult.objects.filter(child_id=child_id)
        serializer = SurveySerializer(survey_object, many=True)

        return Response(serializer.data)


class SurveyResultsAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    serializer_class = SurveySerializer(many=True)

    @swagger_auto_schema(
        operation_description='Get survey results by child_id',
        responses={
            200: openapi.Response('Successful response', OneSurveyResultSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def get(self, request, *args, **kwargs):
        child_id = self.kwargs["child_id"]

        survey_object = SurveyResult.objects.filter(child_id=child_id)
        serializer = SurveySerializer(survey_object, many=True)

        return Response(serializer.data)


class SurveyResultsAPIView(APIView):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)
    serializer_class = SurveySerializer(many=True)

    @swagger_auto_schema(
        operation_description='Get survey results by child_id',
        responses={
            200: openapi.Response('Successful response', OneSurveyResultSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),
        }
    )
    def get(self, request, *args, **kwargs):
        child_id = self.kwargs["child_id"]

        survey_object = SurveyResult.objects.filter(child_id=child_id)
        serializer = SurveySerializer(survey_object, many=True)

        return Response(serializer.data)

