from django.shortcuts import render

# Create your views here.
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticated

from core.defaults.pagination import DefaultPagination
from kindergarten.models import VBMAPP, VbmappFirstLevel, VbmappSecondLevel, VbmappThirdLevel, Group, Course, \
    IndividualVisit, GroupVisit
from kindergarten.permissions import VBMAPPPermissions
from kindergarten.serializers import VBMAPPSerializer, VBMAPPFirstLevelSerializer, VBMAPPSecondLevelSerializer, \
    VBMAPPThirdLevelSerializer, GroupSerializer, CourseSerializer, IndividualVisitSerializer, GroupVisitSerializer


class VBMappViewSet(viewsets.ModelViewSet):
    queryset = VBMAPP.objects
    serializer_class = VBMAPPSerializer

    permission_classes = (VBMAPPPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('id', 'child', 'child_age', 'test_date', 'tester', 'first_level', 'second_level', 'third_level',)
    ordering_fields = ('id', 'child', 'child_age', 'test_date', 'tester',)
    filterset_fields = ('id', 'child', 'child_age', 'test_date', 'tester',)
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


class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects
    serializer_class = GroupSerializer

    permission_classes = (IsAuthenticated,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'name',)
    ordering_fields = ('id', 'name', 'created_at', 'graduated_at')
    filterset_fields = ('id', 'name',)
    ordering = ('id',)


class CousreViewSet(viewsets.ModelViewSet):
    queryset = Course.objects
    serializer_class = CourseSerializer

    permission_classes = (IsAuthenticated,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'title', 'specialist', 'attenders', 'start_date', 'finish_date',)
    ordering_fields = ('id', 'title', 'specialist', 'start_date', 'finish_date')
    filterset_fields = ('id', 'title', 'specialist', 'start_date', 'finish_date')
    ordering = ('id',)


class IndividualVisitViewSet(viewsets.ModelViewSet):
    queryset = IndividualVisit.objects
    serializer_class = IndividualVisitSerializer

    permission_classes = (IsAuthenticated,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'course', 'child', 'date', 'status')
    ordering_fields = ('id', 'course', 'child', 'date',)
    filterset_fields = ('id', 'course', 'child', 'date',)
    ordering = ('id',)


class GroupVisitViewSet(viewsets.ModelViewSet):
    queryset = GroupVisit.objects
    serializer_class = GroupVisitSerializer

    permission_classes = (IsAuthenticated,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'child', 'date', 'status')
    ordering_fields = ('id', 'child', 'date',)
    filterset_fields = ('id', 'child', 'date',)
    ordering = ('id',)



