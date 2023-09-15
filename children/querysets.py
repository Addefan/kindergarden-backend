from django.contrib.postgres.aggregates import ArrayAgg
from django.db.models import QuerySet, F, Value as V, Case, When
from django.db.models.functions import Concat, JSONObject


class ChildQuerySet(QuerySet):
    def fetch_sessions_aggregated_by_children(self) -> QuerySet:
        return self.annotate(
            full_name=Concat("last_name", V(" "), "first_name", V(" "),
                             "patronymic")).values("full_name").annotate(
            results=ArrayAgg(Case(When(session__test__name__isnull=False,
                                       then=JSONObject(result=F("session__interpretation_text"),
                                                       score=F("session__score_count"),
                                                       title=F("session__test__name"),
                                                       date=F("session__started_at"))),
                                  default=JSONObject()))).values("id", "full_name", "results")\
            .order_by("full_name")
