from collections import defaultdict
from datetime import datetime

from dateutil.relativedelta import relativedelta
from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import views, status, viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response

from core.defaults.pagination import DefaultPagination
from core.serializers import ExceptionSerializer
from kindergarten import filters
from kindergarten.filters import VbmappThirdLevelFilterSet, VbmappSecondLevelFilterSet, VbmappFirstLevelFilterSet
from kindergarten.group_and_course_serializers import GroupSerializer, CourseSerializer, DashboardGroupSerializer, \
    DashboardSerializer
from kindergarten.models import VBMAPP, VbmappFirstLevel, VbmappSecondLevel, VbmappThirdLevel, Group, Course, \
    IndividualVisit, GroupVisit
from kindergarten.permissions import VbmappPermissions, GroupAndCoursePermissions, GroupVisitPermissions, \
    CourseVisitPermissions
from kindergarten.serializers import VBMAPPSerializer, VBMAPPFirstLevelSerializer, VBMAPPSecondLevelSerializer, \
    VBMAPPThirdLevelSerializer, IndividualVisitSerializer, GroupVisitSerializer, \
    CountSerializer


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

    def create(self, request, *args, **kwargs):
        if request.data['status'] != '':
            return super(IndividualVisitViewSet, self).create(request, *args, **kwargs)
        else:
            IndividualVisit.objects.filter(date=request.data['date'], child=request.data['child'],
                                           course=request.data['course']).delete()
            return Response({}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_description='Count visits',
        responses={
            200: openapi.Response('Successful authentication response', CountSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    @action(
        methods=['get'],
        detail=False,
        url_path='count',
        url_name='count',
    )
    def count(self, request, **kwargs):
        count = self.filter_queryset(self.get_queryset()).count()
        serializer = CountSerializer(data={
            "total": count
        })
        serializer.is_valid(raise_exception=True)
        return Response(data=serializer.data)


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

    def create(self, request, *args, **kwargs):
        if request.data['status'] != '':
            return super(GroupVisitViewSet, self).create(request, *args, **kwargs)
        else:
            GroupVisit.objects.filter(date=request.data['date'], child=request.data['child']).delete()
            return Response({}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_description='Count visits',
        responses={
            200: openapi.Response('Successful authentication response', CountSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    @action(
        methods=['get'],
        detail=False,
        url_path='count',
        url_name='count',
    )
    def count(self, request, **kwargs):
        count = self.filter_queryset(self.get_queryset()).count()
        serializer = CountSerializer(data={
            "total": count
        })
        serializer.is_valid(raise_exception=True)
        return Response(data=serializer.data)


class DashboardView(views.APIView):

    @swagger_auto_schema(
        operation_description='Dashboard analytics',
        responses={
            200: openapi.Response('Successful authentication response', DashboardSerializer),
            400: openapi.Response('Bad request response', ExceptionSerializer),

        }
    )
    def get(self, request, format=None):
        visits = list()
        truancies = list()
        total = defaultdict(lambda: defaultdict(int))
        current_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        previous_month = current_month - relativedelta(months=1)
        two_months_before = current_month - relativedelta(months=2)
        groups = Group.objects.all()
        for group in groups:
            visits_dict = dict()
            truancies_dict = dict()
            total_dict = dict()
            visits_dict['group'] = DashboardGroupSerializer(group).data
            visits_dict['current'] = GroupVisit.objects.filter(
                date__year=current_month.year,
                date__month=current_month.month,
                status="+"
            ).count()
            total['visits']['current'] += visits_dict['current']

            visits_dict['prev'] = GroupVisit.objects.filter(
                date__year=previous_month.year,
                date__month=previous_month.month,
                status="+"
            ).count()
            total['visits']['prev'] += visits_dict['prev']

            visits_dict['two_months_before'] = GroupVisit.objects.filter(
                date__year=two_months_before.year,
                date__month=two_months_before.month,
                status="+"
            ).count()
            total['visits']['two_months_before'] += visits_dict['two_months_before']

            truancies_dict['group'] = DashboardGroupSerializer(group).data
            truancies_dict['current'] = GroupVisit.objects.filter(
                ~Q(status='+'),
                date__year=current_month.year,
                date__month=current_month.month,

            ).count()
            total['truancies']['current'] += truancies_dict['current']

            truancies_dict['prev'] = GroupVisit.objects.filter(
                ~Q(status='+'),
                date__year=previous_month.year,
                date__month=previous_month.month,

            ).count()
            total['truancies']['prev'] += truancies_dict['prev']

            truancies_dict['two_months_before'] = GroupVisit.objects.filter(
                ~Q(status='+'),
                date__year=two_months_before.year,
                date__month=two_months_before.month,
            ).count()
            total['truancies']['two_months_before'] += truancies_dict['two_months_before']
            visits.append(visits_dict)
            truancies.append(truancies_dict)

        return Response(data={"visits": visits, "truancies": truancies, 'total': total})
