import codecs
import json

from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django_filters import OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticated

from core.defaults.pagination import DefaultPagination
from yandexforms.models import Form, Answer
from yandexforms.serializers import FormSerializer, AnswerSerializer


@csrf_exempt
def log_request(request):
    string = request.body.decode('utf-8')
    string = codecs.decode(string, 'unicode_escape')
    string = string.replace('\n', '\\u0000')
    rpc = json.loads(string)
    answers = rpc['params']['answers']
    title = rpc['params']['title']
    form_id = rpc['params']['form_id']
    answers = answers.split('\0\0')
    answers = [i.split('\0') for i in answers]
    form = Form.objects.create(form_id=form_id, title=title)
    for question, answer in answers:
        Answer.objects.create(form=form, question=question, answer=answer)
    return HttpResponse('ok', status=200, )


class FormViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Form.objects
    serializer_class = FormSerializer

    permission_classes = (IsAuthenticated,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'title',)
    ordering_fields = ('id', 'title',)
    filterset_fields = ('id', 'title',)
    ordering = ('id',)


class AnswerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Answer.objects
    serializer_class = AnswerSerializer

    permission_classes = (IsAuthenticated,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', '=form_id', 'question', 'answer')
    ordering_fields = ('id', 'form_id', 'question')
    filterset_fields = ('id', 'title', 'question', 'answer')
    ordering = ('id',)