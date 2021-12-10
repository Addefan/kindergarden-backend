from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.filters import OrderingFilter, SearchFilter

from core.defaults.pagination import DefaultPagination
from kindergarten.models import VBMAPP, VbmappFirstLevel, VbmappSecondLevel, VbmappThirdLevel
from kindergarten.permissions import VBMAPPPermissions
from kindergarten.serializers import VBMAPPSerializer, VBMAPPFirstLevelSerializer, VBMAPPSecondLevelSerializer, \
    VBMAPPThirdLevelSerializer


class VBMappViewSet(viewsets.ModelViewSet):
    queryset = VBMAPP.objects
    serializer_class = VBMAPPSerializer

    permission_classes = (VBMAPPPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('id', 'child', 'child_age', 'test_date', 'tester', 'first_level', 'second_level', 'third_level',)
    ordering_fields = ('id', 'child', 'child_age', 'test_date', 'tester',)
    ordering = ('id',)


class VBMappFirstLevelViewSet(viewsets.ModelViewSet):
    queryset = VbmappFirstLevel.objects
    serializer_class = VBMAPPFirstLevelSerializer

    permission_classes = (VBMAPPPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('id',)
    ordering_fields = ('id',)
    ordering = ('id',)


class VBMappSecondLevelViewSet(viewsets.ModelViewSet):
    queryset = VbmappSecondLevel.objects
    serializer_class = VBMAPPSecondLevelSerializer

    permission_classes = (VBMAPPPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('id',)
    ordering_fields = ('id',)
    ordering = ('id',)


class VBMappThirdLevelViewSet(viewsets.ModelViewSet):
    queryset = VbmappThirdLevel.objects
    serializer_class = VBMAPPThirdLevelSerializer

    permission_classes = (VBMAPPPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('id',)
    ordering_fields = ('id',)
    ordering = ('id',)
