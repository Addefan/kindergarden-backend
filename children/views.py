# Create your views here.
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication, SessionAuthentication
from rest_framework.filters import OrderingFilter, SearchFilter

from children.models import Child, Anamnesis, BirthCertificate, MedicalData, Application
from children.permissions import ChildPermissions, ChildInfoPermissions, ApplicationPermissions
from children.serializers import ChildSerializer, AnamnesisSerializer, BirthCertificateSerializer, \
    MedicalDataSerializer, ApplicationSerializer
from core.defaults.pagination import DefaultPagination


class ChildViewSet(viewsets.ModelViewSet):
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
