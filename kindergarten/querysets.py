from django.db.models import Q
from django_cte import CTEQuerySet


class VBMAPPCTEQuerySet(CTEQuerySet):
    def fetch_latest_vbmapp_by_filter_criteria(self, filter_params: Q, **kwargs):
        return self.filter(filter_params).annotate(**kwargs).order_by("-test_date", "-id").first()
