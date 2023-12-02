from collections import OrderedDict
from typing import Type

from django.db.models import Prefetch, Model
from rest_framework.permissions import IsAuthenticated

from children.models import Child
from core.utils.db_utils import ConcatWS
from kindergarten.filters import AggregatedByChildVBMAPPFilterSet, AggregatedByChildVBMAPPFilterBackend
from kindergarten.models import VBMAPP
from kindergarten.permissions import MenuPermissions
from kindergarten.services import VBMAPPService


class MenuPermissionsMixin:
    permission_classes = [IsAuthenticated, MenuPermissions]


class AggregatedByChildVBMAPPMixin:
    model = VBMAPP
    filterset_class = AggregatedByChildVBMAPPFilterSet
    filter_backends = (AggregatedByChildVBMAPPFilterBackend,)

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
