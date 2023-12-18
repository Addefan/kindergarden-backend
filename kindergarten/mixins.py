import re
from abc import abstractmethod, ABC
from collections import OrderedDict
from typing import Type, MutableMapping, TypeVar

from django.db.models import Prefetch, Model
from django.http import Http404
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.viewsets import GenericViewSet

from children.models import Child
from core.utils.db_utils import ConcatWS
from kindergarten.choices import StatusChoices
from kindergarten.models import VBMAPP
from kindergarten.permissions import MenuPermissions
from kindergarten.services import VBMAPPService, set_extra_fields


class MenuPermissionsMixin:
    permission_classes = [IsAuthenticated, MenuPermissions]


class AggregatedByChildVBMAPPMixin:
    model = VBMAPP

    def get_queryset(self):
        return self.model.objects.select_related(
            "vbmappthirdlevel", "vbmappsecondlevel", "vbmappfirstlevel"
        ).prefetch_related(
            Prefetch(
                "child",
                queryset=Child.objects.annotate(full_name=ConcatWS("last_name", "first_name", "patronymic")),
            )
        )


class VBMAPPPassingTestMixin:
    model: Type[Model] = Model

    def get_queryset(self):
        return self.model.objects.all()

    def perform_create(self, serializer):
        vbmapp_id = serializer.data.get("vbmapp")
        prev = (
            self.model.objects.filter(vbmapp__child_id=VBMAPP.objects.get(id=vbmapp_id).child_id)
            .order_by("-vbmapp__test_date", "-id")
            .first()
        )
        data = OrderedDict(vbmapp=vbmapp_id, **VBMAPPService.calculate_vbmapp_skills_points(serializer.data, prev))

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()


class ValidateGroupAttendanceQueryParamMixin:
    query_param = "date"
    query_param_regexp = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    non_existence_message = "Query parameter is required"
    non_validate_message = "Date format must be 'YYYY-MM-DD'"

    def validate_query_params(self, request: Request):
        if request.query_params.get(self.query_param) is None:
            raise ValidationError({self.query_param: self.non_existence_message})

        if self.query_param_regexp.fullmatch(request.query_params.get(self.query_param)) is None:
            raise ValidationError({self.query_param: self.non_validate_message})


GroupAttendanceViewSetType = TypeVar("GroupAttendanceViewSetType", GenericViewSet, "GroupAttendanceDataFetchMixin")


class GroupAttendanceDataFetchMixin:
    attendance_statuses = (StatusChoices.attended,)
    non_attendance_statuses = (StatusChoices.sick, StatusChoices.absent)

    def get_attendance_statistics(self: GroupAttendanceViewSetType, **kwargs) -> MutableMapping:
        attendance_count = self.filter_queryset(self.get_queryset().filter(status__in=self.attendance_statuses)).count()
        non_attendance_count = self.filter_queryset(
            self.get_queryset().filter(status__in=self.non_attendance_statuses)
        ).count()
        if attendance_count + non_attendance_count == 0:
            raise Http404

        date = self.request.query_params.get("date")

        data = {
            **kwargs,
            "date": date,
            "attended": {
                "count": attendance_count,
            },
            "not_attended": {"count": non_attendance_count},
        }
        set_extra_fields(data)

        return data
