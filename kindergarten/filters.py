import django_filters
from django.db.models import Max, Q
from django.http import Http404
from django_cte import With
from django_filters import rest_framework as filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request

from kindergarten.mixins import ValidateGroupAttendanceQueryParamMixin
from kindergarten.models import (
    IndividualVisit,
    GroupVisit,
    VbmappFirstLevel,
    VbmappSecondLevel,
    VbmappThirdLevel,
    VBMAPP,
    GroupTask,
    GroupTaskMark,
    CourseEvent,
    CourseEventTask,
    CourseEventTaskMark,
    LessonComment,
    Group,
)
from testing_system.filters import SessionAggregatedByChildFilter


class VBMAPPFilterSet(filters.FilterSet):
    class Meta:
        model = VBMAPP
        fields = {
            "id": ["exact"],
            "child": ["exact"],
            "child_age": ["exact"],
            "test_date": ["year__exact", "month__exact", "day__exact"],
            "tester": ["exact"],
        }


class IndividualVisitFilterSet(filters.FilterSet):
    class Meta:
        model = IndividualVisit
        fields = {
            "id": ["exact"],
            "course_event": ["exact"],
            "course_event__course": ["exact"],
            "course_event__start": ["date__exact", "date__gte", "date__lte"],
            "course_event__end": ["date__exact", "date__gte", "date__lte"],
            "child": ["exact"],
            "status": ["exact"],
        }


class GroupVisitFilterSet(filters.FilterSet):
    class Meta:
        model = GroupVisit
        fields = {
            "child__group": ["exact"],
            "id": ["exact"],
            "child": ["exact"],
            "date": ["exact", "year__exact", "month__exact", "year__gt", "year__lt", "month__gte", "month__lte"],
            "status": ["exact"],
            "reasons": ["exact"],
        }


class VbmappFirstLevelFilterSet(filters.FilterSet):
    class Meta:
        model = VbmappFirstLevel
        fields = {
            "id": ["exact"],
            "vbmapp__child": ["exact"],
        }


class VbmappSecondLevelFilterSet(filters.FilterSet):
    class Meta:
        model = VbmappSecondLevel
        fields = {
            "id": ["exact"],
            "vbmapp__child": ["exact"],
        }


class VbmappThirdLevelFilterSet(filters.FilterSet):
    class Meta:
        model = VbmappThirdLevel
        fields = {
            "id": ["exact"],
            "vbmapp__child": ["exact"],
        }


class GroupTaskFilterSet(filters.FilterSet):
    class Meta:
        model = GroupTask
        fields = {
            "date": [
                "exact",
                "year__exact",
                "month__exact",
                "day__exact",
                "year__gte",
                "year__lte",
                "month__lte",
                "month__gte",
            ],
            "group": ["exact"],
        }


class GroupTaskMarkFilterSet(filters.FilterSet):
    class Meta:
        model = GroupTaskMark
        fields = {
            "task__date": [
                "exact",
                "year__exact",
                "month__exact",
                "day__exact",
                "year__gte",
                "year__lte",
                "month__lte",
                "month__gte",
            ],
            "child__group": ["exact"],
        }


class CourseEventFilterSet(filters.FilterSet):
    class Meta:
        model = CourseEvent
        fields = {
            "course": ["exact"],
            "course__attenders": ["exact"],
            "start": ["exact", "lte", "gte", "date__exact", "date__lte", "date__gte"],
            "end": ["exact", "lte", "gte", "date__exact", "date__lte", "date__gte"],
            "course__title": ["icontains"],
        }


class CourseTaskFilterSet(filters.FilterSet):
    class Meta:
        model = CourseEventTask
        fields = {"course_event__course": ["exact"], "course_event": ["exact"]}


class CourseTaskMarkFilterSet(filters.FilterSet):
    class Meta:
        model = CourseEventTaskMark
        fields = {"task": ["exact"], "child": ["exact"]}


class LessonCommentFilterSet(filters.FilterSet):
    class Meta:
        model = LessonComment
        fields = {
            "id": ["exact"],
            "creator": ["exact"],
            "lesson": ["exact"],
        }


class AggregatedByChildVBMAPPFilterSet(SessionAggregatedByChildFilter):
    pass


class AggregatedByChildVBMAPPFilterBackend(DjangoFilterBackend):
    def filter_queryset(self, request, queryset, view):
        cte = With(
            VBMAPP.objects.values("child_id")
            .annotate(test_date=Max("test_date"))
            .values("child_id", "test_date")
            .distinct()
        )
        cte = (
            cte.join(queryset, child_id=cte.col.child_id, test_date=cte.col.test_date)
            .with_cte(cte)
            .distinct("child_id")
        )

        return super(AggregatedByChildVBMAPPFilterBackend, self).filter_queryset(request, cte, view)


class GroupAttendanceAggregatedByDateFilterSet(filters.FilterSet):
    date = django_filters.DateFilter(field_name="date", lookup_expr="exact", label="date")

    class Meta:
        fields = ("date",)


class GroupAttendanceAggregatedByDateFilterBackend(ValidateGroupAttendanceQueryParamMixin, DjangoFilterBackend):
    attendance_status = "П"

    def filter_queryset(self, request, queryset, view):
        self.validate_query_params(request)
        if not GroupVisit.objects.filter(date=request.query_params.get("date")).exists():
            raise Http404

        filter_params = Q(status=self.attendance_status)
        if view.action == "retrieve":
            filter_params &= Q(child__group_id=view.kwargs.get("group"))

        queryset = queryset.filter(filter_params)
        return super(GroupAttendanceAggregatedByDateFilterBackend, self).filter_queryset(request, queryset, view)
