from calendar import monthrange
from datetime import datetime, timedelta
from functools import partial
from operator import is_not

import pytz
from dateutil.relativedelta import relativedelta
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Count, Q, Value
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg import openapi
from drf_yasg.openapi import Parameter
from drf_yasg.utils import swagger_auto_schema
from openpyxl.styles import Alignment
from openpyxl.utils import get_column_letter
from openpyxl.workbook import Workbook
from rest_framework import views, status, viewsets, mixins, generics
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, NotFound
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.generics import ListAPIView, GenericAPIView
from rest_framework.mixins import ListModelMixin, RetrieveModelMixin
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from children.models import Child
from core.defaults.exceptions import DateParseException
from core.defaults.pagination import DefaultPagination
from core.defaults.permissions import IsSupervisor, IsSuperuser
from core.serializers import ExceptionSerializer
from kindergarten import filters
from kindergarten.filters import (
    VbmappThirdLevelFilterSet,
    VbmappSecondLevelFilterSet,
    VbmappFirstLevelFilterSet,
    VBMAPPFilterSet,
    GroupTaskFilterSet,
    GroupTaskMarkFilterSet,
    CourseEventFilterSet,
    CourseTaskFilterSet,
    CourseTaskMarkFilterSet,
    LessonCommentFilterSet,
    GroupAttendanceAggregatedByDateFilterBackend,
    AggregatedByChildVBMAPPFilterSet,
    AggregatedByChildVBMAPPFilterBackend,
)
from kindergarten.group_and_course_serializers import (
    GroupSerializer,
    DashboardSerializer,
    DashboardGroupSerializer,
    CourseSerializer,
)
from kindergarten.mixins import (
    MenuPermissionsMixin,
    AggregatedByChildVBMAPPMixin,
    VBMAPPPassingTestMixin,
    GroupAttendanceDataFetchMixin,
    ValidateGroupAttendanceQueryParamMixin,
)
from kindergarten.models import (
    VBMAPP,
    VbmappFirstLevel,
    VbmappSecondLevel,
    VbmappThirdLevel,
    Group,
    Course,
    IndividualVisit,
    GroupVisit,
    GroupTask,
    GroupTaskMark,
    TaskFile,
    CourseEvent,
    CourseEventTask,
    CourseEventTaskMark,
    Lesson,
    HomeWork,
    LessonComment,
    OrganizedEducationalActivity,
    EducationalArea,
    Menu,
    Dish,
)
from kindergarten.permissions import (
    VbmappPermissions,
    CoursePermissions,
    GroupVisitPermissions,
    CourseVisitPermissions,
    GroupPermissions,
    GroupTaskPermissions,
    TaskFilePermissions,
    TaskMarkPermissions,
    CourseTaskPermissions,
    CourseTaskMarkPermissions,
    LessonPermissions,
    HomeWorkPermissions,
    LessonCommentPermissions,
)
from kindergarten.serializers import (
    VBMAPPSerializer,
    VBMAPPFirstLevelSerializer,
    VBMAPPSecondLevelSerializer,
    VBMAPPThirdLevelSerializer,
    IndividualVisitSerializer,
    GroupVisitSerializer,
    CountSerializer,
    GroupVisitListSerializer,
    TestDateSerializer,
    GroupTaskSerializer,
    GroupTaskMarkSerializer,
    TaskFileSerializer,
    CreateTaskSerializer,
    NotNestedCourseEventSerializer,
    CourseTaskCreateSerializer,
    CourseTaskSerializer,
    CourseTaskMarkSerializer,
    CreateIndividualVisitSerializer,
    CourseEventWithTaskSerializer,
    LessonSerializer,
    HomeWorkSerializer,
    LessonCommentCreateSerializer,
    LessonCommentViewSerializer,
    LessonCreateSerializer,
    HomeWorkCreateSerializer,
    LessonUpdateSerializer,
    MenuSerializer,
    MenuCreatingSerializer,
    DishSerializer,
    ReportSerializer,
    AggregatedByChildVBMAPPListSerializer,
    AggregatedByChildVBMAPPDetailSerializer,
    VBMAPPRadarChartSerializer,
    GroupAttendanceAggregatedByDateRetrieveSerializer,
    GroupAttendanceAggregatedByDateListSerializer,
    MenuUpdatingSerializer,
    ImageCompressingSerializer,
)
from kindergarten.services import (
    get_queryset_for_report,
    get_count_of_group_visits,
    get_compressed_image,
)
from management.models import Holiday
from management.serializers import HolidaySerializer
from staff.models import Specialist
from testing_system.mappings import months_generalization
from testing_system.views import ChildIdParamCheckingMixin
from users.enums import BaseUserRole
from users.serializers import OrganizedEducationalActivitySerializer, EducationalAreaSerializer


class VBMappViewSet(viewsets.ModelViewSet):
    model = VBMAPP
    serializer_class = VBMAPPSerializer

    permission_classes = (VbmappPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = (
        "id",
        "child",
        "child_age",
        "test_date",
        "tester",
        "first_level",
        "second_level",
        "third_level",
    )
    ordering_fields = (
        "id",
        "child",
        "child_age",
        "test_date",
        "tester",
    )
    filterset_class = VBMAPPFilterSet
    ordering = ("id",)

    def get_queryset(self):
        return self.model.objects.select_related(
            "vbmappfirstlevel", "vbmappsecondlevel", "vbmappthirdlevel", "tester", "tester__user"
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @swagger_auto_schema(
        operation_description="Get dates of VBMAPP tests for child with {child_id}",
        responses={
            200: openapi.Response("Successful response", TestDateSerializer(many=True)),
            400: openapi.Response("Bad request response", ExceptionSerializer),
            401: openapi.Response("Invalid credentials response", ExceptionSerializer),
        },
    )
    @action(
        methods=["get"],
        url_path=r"(?P<child_id>[^/.]+)/dates",
        url_name="dates-for-child",
        detail=False,
    )
    def get_dates(self, request, child_id):
        return Response(data=VBMAPP.objects.filter(child_id=child_id).values("test_date"))


class VBMappFirstLevelViewSet(VBMAPPPassingTestMixin, viewsets.ModelViewSet):
    model = VbmappFirstLevel
    serializer_class = VBMAPPFirstLevelSerializer

    permission_classes = (VbmappPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ("id",)
    ordering_fields = ("id", "vbmapp")
    filterset_class = VbmappFirstLevelFilterSet
    ordering = (
        "id",
        "vbmapp",
    )


class VBMappSecondLevelViewSet(VBMAPPPassingTestMixin, viewsets.ModelViewSet):
    model = VbmappSecondLevel
    serializer_class = VBMAPPSecondLevelSerializer

    permission_classes = (VbmappPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ("id",)
    ordering_fields = ("id", "vbmapp")
    filterset_class = VbmappSecondLevelFilterSet
    ordering = (
        "id",
        "vbmapp",
    )


class VBMappThirdLevelViewSet(VBMAPPPassingTestMixin, viewsets.ModelViewSet):
    model = VbmappThirdLevel
    serializer_class = VBMAPPThirdLevelSerializer

    permission_classes = (VbmappPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ("id",)
    ordering_fields = ("id", "vbmapp")
    filterset_class = VbmappThirdLevelFilterSet
    ordering = (
        "id",
        "vbmapp",
    )


class AggregatedByChildVBMAPPBaseView(AggregatedByChildVBMAPPMixin, ListAPIView):
    filterset_class = AggregatedByChildVBMAPPFilterSet
    filter_backends = (AggregatedByChildVBMAPPFilterBackend,)


class AggregatedByChildVBMAPPListAPIView(AggregatedByChildVBMAPPBaseView):
    serializer_class = AggregatedByChildVBMAPPListSerializer


class AggregatedByChildVBMAPPDetailAPIView(AggregatedByChildVBMAPPBaseView):
    serializer_class = AggregatedByChildVBMAPPDetailSerializer


class VBMAPPRadarChartView(ChildIdParamCheckingMixin, ListAPIView):
    serializer_class = VBMAPPRadarChartSerializer
    model = VBMAPP

    def get_queryset(self):
        child_id = self.check_child_id()

        filter_params = Q(child_id=child_id)
        queryset = self.model.objects.select_related("vbmappfirstlevel", "vbmappsecondlevel", "vbmappthirdlevel")

        return list(
            filter(
                partial(is_not, None),
                [
                    queryset.fetch_latest_vbmapp_by_filter_criteria(
                        filter_params & Q(test_date__month__in=months_generalization[month]), month=Value(month)
                    )
                    for month in months_generalization
                ],
            )
        )


class GroupViewSet(viewsets.ModelViewSet):
    serializer_class = GroupSerializer

    http_method_names = ["get"]
    permission_classes = (GroupPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ("=id", "name")
    ordering_fields = ("id", "name")
    filterset_fields = (
        "id",
        "name",
    )
    ordering = ("id",)

    def get_queryset(self):
        if self.request.user.role == "specialist":
            return Group.objects.filter(specialists=self.request.user.specialist)
        elif self.request.user.role in ["supervisor", "superuser"]:
            return Group.objects.all()
        else:
            return (
                Group.objects.none()
            )  # Seems like overquerying, but is done to avoid AttributeErrors somewhere inside if they occur


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects
    serializer_class = CourseSerializer

    http_method_names = ["get"]
    permission_classes = (CoursePermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = (
        "=id",
        "title",
        "specialist",
        "attenders",
        "start_date",
        "finish_date",
    )
    ordering_fields = ("id", "title", "specialist", "start_date", "finish_date")
    filterset_fields = ("id", "title", "specialist", "start_date", "finish_date")
    ordering = ("id",)


class IndividualVisitViewSet(viewsets.ModelViewSet):
    serializer_class = IndividualVisitSerializer

    permission_classes = (CourseVisitPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ("=id", "course_event", "child", "status")
    ordering_fields = (
        "id",
        "course_event",
        "child",
        "status",
    )
    filterset_class = filters.IndividualVisitFilterSet
    ordering = ("id",)

    def get_queryset(self):
        if self.request.user.role == "specialist":
            return IndividualVisit.objects.filter(
                course_event__course__in=self.request.user.specialist.course_set.all()
            )
        elif self.request.user.role == "parent":
            return IndividualVisit.objects.filter(child__in=self.request.user.parent.user.child_set.all())
        elif self.request.user.role in ["supervisor", "superuser"]:
            return IndividualVisit.objects.all()

    def create(self, request, *args, **kwargs):
        self.serializer_class = CreateIndividualVisitSerializer
        if request.data["status"] != "":
            return super(IndividualVisitViewSet, self).create(request, *args, **kwargs)
        else:
            IndividualVisit.objects.filter(
                date=request.data["date"], child=request.data["child"], course=request.data["course"]
            ).delete()
            return Response({}, status=status.HTTP_200_OK)

    def update(self, request, *args, **kwargs):
        self.serializer_class = CreateIndividualVisitSerializer
        return super(IndividualVisitViewSet, self).update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        self.serializer_class = CreateIndividualVisitSerializer
        return super(IndividualVisitViewSet, self).partial_update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Count visits",
        responses={
            200: openapi.Response("Successful authentication response", CountSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    @action(
        methods=["get"],
        detail=False,
        url_path="count",
        url_name="count",
    )
    def count(self, request, **kwargs):
        count = self.filter_queryset(self.get_queryset()).count()
        serializer = CountSerializer(data={"total": count})
        serializer.is_valid(raise_exception=True)
        return Response(data=serializer.data)


@method_decorator(
    name="create",
    decorator=swagger_auto_schema(
        operation_description="Create or delete group visit. "
        "You can update created visits by passing the same child with the same date. "
        "To add info about 'reasons' use PUT/PATCH method"
    ),
)
@method_decorator(
    name="update",
    decorator=swagger_auto_schema(
        operation_description="Use to update info about group visit reasons. "
        "Just pass reasons like 'first_reason,second_reason,...'"
    ),
)
@method_decorator(
    name="partial_update",
    decorator=swagger_auto_schema(
        operation_description="Use to update info about group visit reasons. "
        "Just pass reasons like 'first_reason,second_reason,...'"
    ),
)
class GroupVisitViewSet(viewsets.ModelViewSet):
    serializer_class = GroupVisitSerializer

    permission_classes = (GroupVisitPermissions,)
    authentication_classes = (TokenAuthentication,)
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ("=id", "child", "date", "status", "reasons")
    ordering_fields = (
        "id",
        "child",
        "date",
    )
    filterset_class = filters.GroupVisitFilterSet
    ordering = ("id",)

    def get_queryset(self):
        if self.request.user.role == BaseUserRole.PARENT:
            return GroupVisit.objects.filter(child__in=self.request.user.child_set.all())
        return GroupVisit.objects

    def create(self, request, *args, **kwargs):
        if request.data["status"] != "":
            return super(GroupVisitViewSet, self).create(request, *args, **kwargs)

        GroupVisit.objects.filter(date=request.data["date"], child=request.data["child"]).delete()
        return Response({}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_description="Count visits",
        responses={
            200: openapi.Response("Successful response", GroupVisitListSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def list(self, request: Request, *args, **kwargs):
        date_filters = dict((filter(lambda s: s[0].startswith("date"), request.query_params.items())))
        holidays = Holiday.objects.filter(**date_filters)
        results = self.filter_queryset(self.get_queryset())
        serializer = GroupVisitListSerializer(
            {
                "holidays": holidays,
                "results": results,
            }
        )
        # serializer.is_valid(raise_exception=True)
        return Response(data=serializer.data)

    @swagger_auto_schema(
        operation_description="Count visits",
        responses={
            200: openapi.Response("Successful response", HolidaySerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    @action(
        methods=["get"],
        detail=False,
        url_path="holidays",
        url_name="holidays",
        filterset_class=None,
    )
    def holidays(self, request: Request, *args, **kwargs):
        return Response(data=HolidaySerializer(Holiday.objects.all(), many=True).data)

    @swagger_auto_schema(
        operation_description="Count visits",
        responses={
            200: openapi.Response("Successful response", CountSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    @action(
        methods=["get"],
        detail=False,
        url_path="count",
        url_name="count",
    )
    def count(self, request, **kwargs):
        count = self.filter_queryset(self.get_queryset()).count()
        serializer = CountSerializer(data={"total": count})
        serializer.is_valid(raise_exception=True)
        return Response(data=serializer.data)


class DashboardView(views.APIView):
    permission_classes = [IsSupervisor | IsSuperuser]

    @swagger_auto_schema(
        operation_description="Dashboard analytics",
        responses={
            200: openapi.Response("Successful response", DashboardSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def get(self, request, format=None):
        current_month = datetime.today().replace(day=1)
        month_range = [current_month, current_month - relativedelta(months=1), current_month - relativedelta(months=2)]

        holidays = Holiday.objects.aggregate(
            current=Count("id", filter=Q(date__gte=month_range[0], date__lte=datetime.today())),
            prev=Count("id", filter=Q(date__gte=month_range[1], date__lt=month_range[0])),
            two_months=Count("id", filter=Q(date__gte=month_range[2], date__lt=month_range[1])),
        )

        current_visits_count = get_count_of_group_visits(date__gte=month_range[0], date__lte=datetime.today())
        prev_visits_count = get_count_of_group_visits(date__gte=month_range[1], date__lt=month_range[0])
        two_months_visits_count = get_count_of_group_visits(date__gte=month_range[2], date__lt=month_range[1])

        current_days = datetime.now().day
        prev_days = monthrange(month_range[1].year, month_range[1].month)[1]
        two_months_days = monthrange(month_range[2].year, month_range[2].month)[1]

        groups = Group.objects.filter(graduated_at__gte=current_month)

        visits, truancies = [], []
        for group in groups:
            group_data = DashboardGroupSerializer(group).data
            visits.append(
                {
                    "group": group_data,
                    "current": current_visits_count[group.id],
                    "prev": prev_visits_count[group.id],
                    "two_months_before": two_months_visits_count[group.id],
                }
            )
            truancies.append(
                {
                    "group": group_data,
                    "current": current_days - current_visits_count[group.id] - holidays["current"],
                    "prev": prev_days - prev_visits_count[group.id] - holidays["prev"],
                    "two_months_before": two_months_days - two_months_visits_count[group.id] - holidays["two_months"],
                }
            )

        return Response(data={"visits": visits, "truancies": truancies})


class GroupTaskViewSet(viewsets.ModelViewSet):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (GroupTaskPermissions,)

    serializer_class = GroupTaskSerializer
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = (
        "=id",
        "date",
    )
    ordering_fields = (
        "id",
        "date",
    )
    filterset_class = GroupTaskFilterSet
    ordering = ("id",)

    def create(self, request, *args, **kwargs):
        serializer = CreateTaskSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        serializer = GroupTaskSerializer(instance)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        self.serializer_class = CreateTaskSerializer
        serializer = self.get_serializer(self.get_object(), request.data, partial=True, context={"request": request})
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        serializer = GroupTaskSerializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def get_queryset(self):
        if self.request.user.role == "parent":
            return GroupTask.objects.filter(group__child__in=self.request.user.child_set.all()).distinct()
        if self.request.user.role == "specialist":
            return GroupTask.objects.filter(group__specialists=self.request.user.specialist)
        if self.request.user.role == "supervisor":
            return GroupTask.objects.all()
        else:
            raise PermissionDenied()

    @action(
        methods=["POST"],
        detail=True,
        url_path="setMark",
        url_name="set-mark",
        serializer_class=GroupTaskMarkSerializer,
    )
    def set_mark(self, request, pk=None):
        try:
            group_task = GroupTask.objects.get(pk=pk)
        except ObjectDoesNotExist:
            raise Http404()
        serializer = self.get_serializer(data=request.data, context={"request": request, "task": group_task})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(data=serializer.data, status=status.HTTP_201_CREATED)


class TaskFileViewSet(viewsets.ModelViewSet):
    queryset = TaskFile.objects

    authentication_classes = (TokenAuthentication,)
    permission_classes = (TaskFilePermissions,)

    serializer_class = TaskFileSerializer
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    ordering = ("id",)


class GroupTaskMarkViewSet(viewsets.ModelViewSet):
    queryset = GroupTaskMark.objects

    authentication_classes = (TokenAuthentication,)
    permission_classes = (TaskMarkPermissions,)
    serializer_class = GroupTaskMarkSerializer
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    filterset_class = GroupTaskMarkFilterSet


class CourseTimetableEventsViewSet(views.APIView):
    @swagger_auto_schema(
        manual_parameters=[
            Parameter(name="start_date", type="string", in_="query", description="Дата начала", pattern="yyyy-mm-dd"),
            Parameter(name="finish_date", type="string", in_="query", description="Дата конца", pattern="yyyy-mm-dd"),
        ],
        responses={
            200: openapi.Response("Successful logout response", NotNestedCourseEventSerializer(many=True)),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def get(self, request, course_id):
        date_format = "%Y-%m-%d"
        if start_date := request.GET.get("start_date"):
            try:
                start_date = datetime.strptime(start_date, date_format).date()
            except Exception as e:
                raise DateParseException(f"{start_date} didn't match {date_format} format")

        if finish_date := request.GET.get("finish_date"):
            try:
                finish_date = datetime.strptime(finish_date, date_format).date()
            except Exception as e:
                raise DateParseException(f"{finish_date} didn't match {date_format} format")

        try:
            course = Course.objects.get(id=course_id)
        except Course.DoesNotExist:
            return Response(status=404, data={"message": "Page not found"})

        if not start_date:
            start_date = course.start_date

        if not finish_date:
            finish_date = course.finish_date

        events = CourseEvent.objects.filter(course=course, start__gte=start_date, end__lte=finish_date)

        serializer = NotNestedCourseEventSerializer(events, many=True)
        return Response(serializer.data)


class CourseEventsViewSet(mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (IsAuthenticated,)

    serializer_class = CourseEventWithTaskSerializer
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    ordering = (
        "start",
        "end",
        "course",
    )
    filterset_class = CourseEventFilterSet

    def get_queryset(self):
        if self.request.GET.get("individual") == "true":
            query = CourseEvent.objects.annotate(attenders_count=Count("course__attenders")).filter(attenders_count=1)
        else:
            query = CourseEvent.objects
        if self.request.user.role == "specialist":
            return query.filter(course__specialist=self.request.user.specialist)
        elif self.request.user.role in ["supervisor", "superuser"]:
            return query
        elif self.request.user.role == "parent":
            return query.filter(course__attenders__in=self.request.user.child_set.all())
        else:
            return CourseEvent.objects.none()

    @swagger_auto_schema(
        manual_parameters=[
            Parameter(name="individual", type="boolean", in_="query", description="Show individual events only"),
        ],
        responses={
            200: openapi.Response("Successful logout response", NotNestedCourseEventSerializer(many=True)),
            400: openapi.Response("Bad request response", ExceptionSerializer),
        },
    )
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class CourseTaskViewSet(viewsets.ModelViewSet):
    authentication_classes = (TokenAuthentication,)
    permission_classes = (CourseTaskPermissions,)

    serializer_class = CourseTaskSerializer
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = (
        "=id",
        "date",
    )
    ordering_fields = (
        "id",
        "date",
    )
    filterset_class = CourseTaskFilterSet
    ordering = ("id",)

    def create(self, request, *args, **kwargs):
        serializer = CourseTaskCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        serializer = CourseTaskSerializer(instance)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        self.serializer_class = CourseTaskCreateSerializer
        serializer = self.get_serializer(self.get_object(), request.data, partial=True, context={"request": request})
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        serializer = CourseTaskSerializer(instance)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def get_queryset(self):
        if self.request.user.role == "parent":
            return CourseEventTask.objects.filter(
                course_event__course__attenders__in=self.request.user.child_set.all()
            ).distinct()

        if self.request.user.role == "specialist":
            return CourseEventTask.objects.filter(course_event__course__specialist=self.request.user.specialist)

        if self.request.user.role == "supervisor":
            return CourseEventTask.objects.all()

        else:
            raise PermissionDenied()

    @action(
        methods=["POST"],
        detail=True,
        url_path="setMark",
        url_name="set-mark",
        serializer_class=CourseTaskMarkSerializer,
    )
    def set_mark(self, request, pk=None):
        try:
            course_task = CourseEventTask.objects.get(pk=pk)
        except ObjectDoesNotExist:
            raise Http404()
        serializer = self.get_serializer(data=request.data, context={"request": request, "task": course_task})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(data=serializer.data, status=status.HTTP_201_CREATED)


class CourseTaskMarkViewSet(viewsets.ModelViewSet):
    queryset = CourseEventTaskMark.objects

    authentication_classes = (TokenAuthentication,)
    permission_classes = (CourseTaskMarkPermissions,)
    serializer_class = CourseTaskMarkSerializer
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    filterset_class = CourseTaskMarkFilterSet


class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.select_related("child", "group", "educational_area", "specialist")

    authentication_classes = (TokenAuthentication,)
    permission_classes = (LessonPermissions,)

    ordering_fields = ("start_date", "start_time")
    ordering = ("start_date", "start_time")

    def get_queryset(self):
        if self.action == "list" or self.action == "retrieve":
            self.queryset = self.queryset.prefetch_related("comments")

        if self.request.user.role == "specialist":
            specialist = Specialist.objects.filter(user_id=self.request.user.id).first()
            return self.queryset.filter(specialist__id=specialist.id)

        elif self.request.user.role == "parent":
            children = Child.objects.filter(user__id=self.request.user.id).all()
            group_ids = [child.group_id for child in children]
            return self.queryset.filter(Q(child__id__in=children) | Q(group__id__in=group_ids)).all()

        elif self.request.user.role in ["supervisor", "superuser"]:
            return self.queryset.all()

    def get_serializer_class(self):
        if self.action == "update":
            return LessonUpdateSerializer
        elif self.action == "list" or self.action == "retrieve":
            return LessonSerializer
        return LessonCreateSerializer

    @swagger_auto_schema(
        operation_description="Get all educational activities for lesson",
        responses={
            200: openapi.Response("Successful response", OrganizedEducationalActivitySerializer(many=True)),
            400: openapi.Response("Bad request response", ExceptionSerializer),
            401: openapi.Response("Invalid credentials response", ExceptionSerializer),
        },
    )
    def get_educational_activities(self, request, pk):
        queryset = OrganizedEducationalActivity.objects.filter(lesson_id=pk)
        serializer = OrganizedEducationalActivitySerializer(queryset, many=True)
        return Response(data=serializer.data)

    @swagger_auto_schema(
        operation_description="Create educational activities for lesson",
        responses={
            200: openapi.Response("Successful response", OrganizedEducationalActivitySerializer(many=True)),
            400: openapi.Response("Bad request response", ExceptionSerializer),
            401: openapi.Response("Invalid credentials response", ExceptionSerializer),
        },
    )
    def post_educational_activities(self, request, pk):
        data = request.data
        for obj in data:
            obj["lesson"] = pk
        serializer = OrganizedEducationalActivitySerializer(data=data, many=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(data=serializer.data)

    @swagger_auto_schema(
        operation_description="Delete educational activity for lesson",
        responses={
            200: openapi.Response("Successful response"),
            400: openapi.Response("Bad request response", ExceptionSerializer),
            401: openapi.Response("Invalid credentials response", ExceptionSerializer),
        },
    )
    def delete_educational_activities(self, request, pk, educational_activity_id):
        OrganizedEducationalActivity.objects.filter(id=educational_activity_id, lesson_id=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class HomeWorkViewSet(viewsets.ModelViewSet):
    queryset = HomeWork.objects.select_related("lesson")

    authentication_classes = (TokenAuthentication,)
    permission_classes = (HomeWorkPermissions,)
    serializer_class = HomeWorkCreateSerializer

    def list(self, request, *args, **kwargs):
        self.serializer_class = HomeWorkSerializer
        return super(HomeWorkViewSet, self).list(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        self.serializer_class = HomeWorkSerializer
        return super(HomeWorkViewSet, self).retrieve(request, *args, **kwargs)


class LessonCommentViewSet(viewsets.ModelViewSet):
    serializer_class = LessonCommentCreateSerializer

    authentication_classes = (TokenAuthentication,)
    permission_classes = (
        IsAuthenticated,
        LessonCommentPermissions,
    )
    filter_backends = (DjangoFilterBackend, OrderingFilter, SearchFilter)
    pagination_class = DefaultPagination

    search_fields = ("id",)
    ordering_fields = ("id", "creator", "lesson")
    filterset_class = LessonCommentFilterSet
    ordering = ("id", "creator", "lesson")

    def get_queryset(self):
        if self.request.user.role in ["specialist", "superuser"]:
            return LessonComment.objects

        elif self.request.user.role == "parent":
            return LessonComment.objects.filter(is_internal=False).all()

    def list(self, request, *args, **kwargs):
        self.serializer_class = LessonCommentViewSerializer
        queryset = self.get_queryset()
        queryset = self.filter_queryset(queryset)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        self.serializer_class = LessonCommentViewSerializer
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class EducationalAreaViewSet(viewsets.ModelViewSet):
    serializer_class = EducationalAreaSerializer
    queryset = EducationalArea.objects.all()


class MenuViewSet(MenuPermissionsMixin, viewsets.ModelViewSet):
    http_method_names = ["get", "post", "put", "delete"]

    def get_queryset(self):
        return Menu.objects.prefetch_related("dishes").order_by("-date")

    def get_serializer_class(self):
        if self.action in ["list", "retrieve", "create"]:
            return MenuCreatingSerializer
        if self.action == "update":
            return MenuUpdatingSerializer
        return MenuSerializer


class MenuDishViewSet(MenuPermissionsMixin, viewsets.ModelViewSet):
    serializer_class = DishSerializer
    http_method_names = ["get", "post", "put", "delete"]
    queryset = Dish.objects.all()


class ReportView(generics.ListAPIView):
    serializer_class = ReportSerializer
    pagination_class = DefaultPagination

    permission_classes = [IsSupervisor | IsSuperuser]

    def get_queryset(self):
        start_date, end_date = self.request.GET.get("start_date", ""), self.request.GET.get("end_date", "")
        return get_queryset_for_report(start_date, end_date)

    @swagger_auto_schema(
        operation_description="Report per days for supervisor",
        manual_parameters=[
            openapi.Parameter(
                "start_date",
                openapi.IN_QUERY,
                description="Дата начала отчета в формате YYYY-MM-DD",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "end_date",
                openapi.IN_QUERY,
                description="Дата окончания отчета в формате YYYY-MM-DD",
                type=openapi.TYPE_STRING,
            ),
        ],
        responses={
            200: openapi.Response("Successful response", ReportSerializer),
            400: openapi.Response("Bad request response", ExceptionSerializer),
            401: openapi.Response("Invalid credentials response"),
            403: openapi.Response("Access denied, not specialist"),
        },
    )
    def get(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        if len(queryset) == 0:
            return Response(
                ExceptionSerializer(
                    {"message": {"detail": "Параметры start_date и end_date не верны или не были предоставлены"}}
                ).data,
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(self.get_serializer(queryset, many=True).data, status=status.HTTP_200_OK)


class ReportDownloadXLSXView(views.APIView):
    permission_classes = [IsSupervisor | IsSuperuser]

    def get_queryset(self):
        start_date, end_date = self.request.GET.get("start_date", ""), self.request.GET.get("end_date", "")
        return get_queryset_for_report(start_date, end_date)

    @swagger_auto_schema(
        operation_description="Download report per day in .xlsx",
        manual_parameters=[
            openapi.Parameter(
                "start_date",
                openapi.IN_QUERY,
                description="Дата начала отчета в формате YYYY-MM-DD",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "end_date",
                openapi.IN_QUERY,
                description="Дата окончания отчета в формате YYYY-MM-DD",
                type=openapi.TYPE_STRING,
            ),
        ],
        responses={
            200: openapi.Response("Successful response"),
            400: openapi.Response("Bad request response", ExceptionSerializer),
            401: openapi.Response("Invalid credentials response"),
            403: openapi.Response("Access denied, not specialist"),
        },
    )
    def get(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        if len(queryset) == 0:
            return Response(
                ExceptionSerializer(
                    {"message": {"detail": "Параметры start_date и end_date не верны или не были предоставлены"}}
                ).data,
                status=status.HTTP_400_BAD_REQUEST,
            )

        start_date, end_date = request.GET.get("start_date", ""), request.GET.get("end_date", "")
        response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = f"attachment; filename=report_{start_date}_{end_date}.xlsx"

        workbook = Workbook()
        sheet = workbook.active
        headers = [
            "Дата",
            "Присутствующие",
            "Отсутствующие по болезни и другим причинам",
            "Меню на определенную дату",
            "Запланированные мероприятия",
        ]
        for col_num, header in enumerate(headers, 1):
            cell = sheet.cell(row=1, column=col_num, value=header)
            cell.alignment = Alignment(horizontal="center")
            col_letter = get_column_letter(col_num)
            sheet.column_dimensions[col_letter].width = len(header) + 10

        row_num = 2
        for index in range(len(queryset)):
            menu = queryset[index]["menu"]
            text_menu = ""
            if len(menu) > 0:
                dishes = menu[0].dishes.all()
                for dish in dishes:
                    text_menu += f"{dish.name}\n"

            events = queryset[index]["events"]
            text_events = ""
            for event in events:
                event_datetime = event.started_at.astimezone(pytz.timezone("Europe/Moscow"))
                text_events += f"{datetime.strftime(event_datetime, '%H:%M')} - {event.title}\n"

            sheet.cell(row=row_num, column=1, value=datetime.strftime(queryset[index]["date"], "%d.%m.%Y"))
            sheet.cell(row=row_num, column=2, value=queryset[index]["visits_count"])
            sheet.cell(row=row_num, column=3, value=queryset[index]["missing_count"])
            menu_cell = sheet.cell(row=row_num, column=4, value=text_menu)
            menu_cell.alignment = Alignment(wrapText=True)
            events_cell = sheet.cell(row=row_num, column=5, value=text_events)
            events_cell.alignment = Alignment(wrapText=True)

            row_num += 1

        workbook.save(response)

        return response


class AllLessonsListAPIView(ListAPIView):
    serializer_class = LessonSerializer
    queryset = Lesson.objects.select_related("child", "group", "educational_area", "specialist")

    def get_queryset(self):
        user = self.request.user

        if user.role == BaseUserRole.PARENT:
            children = Child.objects.filter(user__id=user.id).all()
            group_ids = [child.group_id for child in children]

            queryset = self.queryset.filter(Q(child__in=children) | Q(group__id__in=group_ids))

            return queryset

        return self.queryset.all()


class GroupAttendanceAggregatedByDateViewSet(
    ListModelMixin, RetrieveModelMixin, GroupAttendanceDataFetchMixin, GenericViewSet
):
    model = GroupVisit
    permission_classes = (IsSupervisor | IsSuperuser,)
    lookup_field = "group"
    lookup_url_kwarg = "group"
    filter_backends = (GroupAttendanceAggregatedByDateFilterBackend,)
    swagger_kwargs = {
        "manual_parameters": (openapi.Parameter("date", openapi.IN_QUERY, required=True, type=openapi.TYPE_STRING),),
        "responses": {
            status.HTTP_400_BAD_REQUEST: f"{ValidateGroupAttendanceQueryParamMixin.non_validate_message} |"
            f" {ValidateGroupAttendanceQueryParamMixin.non_existence_message}",
            status.HTTP_404_NOT_FOUND: str(NotFound.default_detail),
        },
    }

    def get_serializer_class(self):
        if self.action == "list":
            return GroupAttendanceAggregatedByDateListSerializer

        return GroupAttendanceAggregatedByDateRetrieveSerializer

    def get_queryset(self):
        return self.model.objects

    @swagger_auto_schema(**swagger_kwargs)
    def list(self, request, *args, **kwargs):
        instance = self.get_attendance_statistics()
        serializer = self.get_serializer(instance)

        return Response(serializer.data)

    @swagger_auto_schema(**swagger_kwargs)
    def retrieve(self, request, *args, **kwargs):
        return super(GroupAttendanceAggregatedByDateViewSet, self).retrieve(request, *args, **kwargs)

    def get_object(self):
        group = get_object_or_404(Group, id=self.kwargs.get("group"))
        instance = self.get_attendance_statistics(id=group.id, name=group.name)

        return instance


class ImageCompressingView(GenericAPIView):
    serializer_class = ImageCompressingSerializer
    permission_classes = [AllowAny]

    def post(self, request):
        serializer: ImageCompressingSerializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        response: HttpResponse = HttpResponse(content_type="image/jpeg")
        serializer.validated_data.get("image").save(response, "JPEG")
        response['Content-Disposition'] = 'attachment; filename="image.jpeg"'
        response['Cache-Control'] = 'max-age=31536000'
        response['Expires'] = (datetime.now() + timedelta(days=365)).strftime('%a, %d %b %Y %H:%M:%S GMT')

        return response
