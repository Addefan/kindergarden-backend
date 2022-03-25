# Create your views here.
import datetime

from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication, SessionAuthentication
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.parsers import MultiPartParser, JSONParser
from rest_framework.response import Response

from children.models import Child, Anamnesis, BirthCertificate, MedicalData, Application
from children.permissions import ChildPermissions, ChildInfoPermissions, ApplicationPermissions
from children.serializers import ChildSerializer, AnamnesisSerializer, BirthCertificateSerializer, \
    MedicalDataSerializer, ApplicationSerializer, ChildRetrieveSerializer
from core.defaults.pagination import DefaultPagination
from core.serializers import ExceptionSerializer
from management.models import Holiday


class ChildViewSet(viewsets.ModelViewSet):
    # setting this doesn't change anything.
    # Setting only MultiPartParser breaks json data requests
    # parser_classes = (JSONParser, MultiPartParser,)

    queryset = Child.objects
    serializer_class = ChildSerializer

    permission_classes = (ChildPermissions,)
    authentication_classes = (TokenAuthentication, SessionAuthentication)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'first_name', 'last_name', 'patronymic',)
    ordering_fields = ('id', 'user', 'group', 'first_name', 'last_name', 'patronymic')
    filterset_fields = ['id', 'user', 'group', 'first_name', 'last_name', 'patronymic']
    ordering = ('id',)

    @swagger_auto_schema(
        operation_description='Count visits',
        responses={
            200: openapi.Response('Successful response', ChildRetrieveSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    def retrieve(self, request, *args, **kwargs):
        instance: Child = self.get_object()
        serializer: ChildSerializer = self.get_serializer(instance)
        data = {'group_visits': 0,
                'group_truancies': instance.groupvisit_set.count(),  # as far as visits only cover truancies
                'individual_visits': 0,
                'individual_truancies': instance.individualvisit_set.count()}

        last_date = min(datetime.date.today(), instance.group.graduated_at)
        data['group_visits'] = (last_date - instance.group.created_at - datetime.timedelta(
            days=data['group_truancies']) - datetime.timedelta(
            days=Holiday.objects.filter(date__gte=instance.group.created_at, date__lte=last_date).count())).days
        data['individual_visits'] = (last_date - instance.group.created_at - datetime.timedelta(
            days=data['individual_truancies']) - datetime.timedelta(
            days=Holiday.objects.filter(date__gte=instance.group.created_at, date__lte=last_date).count())).days
        data.update(serializer.data)
        return Response(data)


class AnamnesisViewSet(viewsets.ModelViewSet):
    queryset = Anamnesis.objects
    serializer_class = AnamnesisSerializer

    permission_classes = (ChildInfoPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', '=child', 'text',)
    ordering_fields = ('id', 'child',)
    filterset_fields = ('id', 'child',)
    ordering = ('id',)


class BirthCertificateViewSet(viewsets.ModelViewSet):
    queryset = BirthCertificate.objects
    serializer_class = BirthCertificateSerializer

    permission_classes = (ChildInfoPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', '=child', '=series', '=number')
    ordering_fields = ('id', 'child',)
    filterset_fields = ('id', 'child',)
    ordering = ('id',)


class MedicalDataViewSet(viewsets.ModelViewSet):
    queryset = MedicalData.objects
    serializer_class = MedicalDataSerializer

    permission_classes = (ChildInfoPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', '=child',)
    ordering_fields = ('id', 'child',)
    filterset_fields = ('id', 'child',)
    ordering = ('id',)


class ApplicationViewSet(viewsets.ModelViewSet):
    queryset = Application.objects
    serializer_class = ApplicationSerializer

    permission_classes = (ApplicationPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', '=child',)
    ordering_fields = ('id', 'child', 'approved')
    filterset_fields = ('id', 'child',)
    ordering = ('id',)
