from django.db.models import Prefetch
from rest_framework.permissions import IsAuthenticated

from children.models import Child
from core.utils.db_utils import ConcatWS
from kindergarten.filters import AggregatedByChildVBMAPPFilterSet, AggregatedByChildVBMAPPFilterBackend
from kindergarten.models import VBMAPP
from kindergarten.permissions import MenuPermissions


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
