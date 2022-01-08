# Create your views here.
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticated

from core.defaults.pagination import DefaultPagination
from kindergarten import filters
from kindergarten.filters import VbmappThirdLevelFilterSet, VbmappSecondLevelFilterSet, VbmappFirstLevelFilterSet
from kindergarten.models import VBMAPP, VbmappFirstLevel, VbmappSecondLevel, VbmappThirdLevel, Group, Course, \
    IndividualVisit, GroupVisit
from kindergarten.permissions import VbmappPermissions, GroupAndCoursePermissions, GroupVisitPermissions, \
    CourseVisitPermissions
from kindergarten.serializers import VBMAPPSerializer, VBMAPPFirstLevelSerializer, VBMAPPSecondLevelSerializer, \
    VBMAPPThirdLevelSerializer, GroupSerializer, CourseSerializer, IndividualVisitSerializer, GroupVisitSerializer


class VBMappViewSet(viewsets.ModelViewSet):
    queryset = VBMAPP.objects
    serializer_class = VBMAPPSerializer

    permission_classes = (VbmappPermissions,)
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

    permission_classes = (VbmappPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('id',)
    ordering_fields = ('id', 'vbmapp')
    filterset_class = VbmappFirstLevelFilterSet
    ordering = ('id', 'vbmapp',)


class VBMappSecondLevelViewSet(viewsets.ModelViewSet):
    queryset = VbmappSecondLevel.objects
    serializer_class = VBMAPPSecondLevelSerializer

    permission_classes = (VbmappPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('id',)
    ordering_fields = ('id', 'vbmapp')
    filterset_class = VbmappSecondLevelFilterSet
    ordering = ('id', 'vbmapp',)


class VBMappThirdLevelViewSet(viewsets.ModelViewSet):
    queryset = VbmappThirdLevel.objects
    serializer_class = VBMAPPThirdLevelSerializer

    permission_classes = (VbmappPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('id',)
    ordering_fields = ('id', 'vbmapp')
    filterset_class = VbmappThirdLevelFilterSet
    ordering = ('id', 'vbmapp',)


class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects
    serializer_class = GroupSerializer

    permission_classes = (GroupAndCoursePermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'name')
    ordering_fields = ('id', 'name')
    filterset_fields = ('id', 'name',)
    ordering = ('id',)


class CousreViewSet(viewsets.ModelViewSet):
    queryset = Course.objects
    serializer_class = CourseSerializer

    permission_classes = (GroupAndCoursePermissions,)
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

    permission_classes = (CourseVisitPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'course', 'child', 'date', 'status')
    ordering_fields = ('id', 'course', 'child', 'date',)
    filterset_class = filters.IndividualVisitFilterSet
    ordering = ('id',)


class GroupVisitViewSet(viewsets.ModelViewSet):
    queryset = GroupVisit.objects
    serializer_class = GroupVisitSerializer

    permission_classes = (GroupVisitPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ('=id', 'child', 'date', 'status')
    ordering_fields = ('id', 'child', 'date',)
    filterset_class = filters.GroupVisitFilterSet
    ordering = ('id',)
