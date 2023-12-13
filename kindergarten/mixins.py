import re
from abc import abstractmethod, ABC
from collections import OrderedDict
from typing import Type

from django.db.models import Prefetch, Model
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.viewsets import GenericViewSet

from children.models import Child
from core.utils.db_utils import ConcatWS
from kindergarten.models import VBMAPP
from kindergarten.permissions import MenuPermissions
from kindergarten.services import VBMAPPService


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
    non_existance_message = "Query parameter is required"
    non_validate_message = "Date format must be 'YYYY-MM-DD'"

    def validate_query_params(self, request: Request):
        if request.query_params.get(self.query_param) is None:
            raise ValidationError({self.query_param: self.non_existance_message})

        if self.query_param_regexp.fullmatch(request.query_params.get(self.query_param)) is None:
            raise ValidationError({self.query_param: self.non_validate_message})
