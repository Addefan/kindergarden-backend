from django.db.models import Q, QuerySet, Count
from django_cte import CTEQuerySet


class VBMAPPCTEQuerySet(CTEQuerySet):
    def fetch_latest_vbmapp_by_filter_criteria(self, filter_params: Q, **kwargs):
        return self.filter(filter_params).annotate(**kwargs).order_by("-test_date", "-id").first()


class GroupVisitQuerySet(QuerySet):

    def group_visits_by_group_id(self, filter_params):
        return self.filter(filter_params).values("child__group", "date").annotate(group_visit_count=Count("id"))
