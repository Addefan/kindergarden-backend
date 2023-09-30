from django.contrib.postgres.aggregates import ArrayAgg
from django.db.models import QuerySet, F, Value as V, Case, When, Subquery, Max, Q
from django.db.models.functions import Concat, JSONObject

from testing_system.models import Session


class ChildQuerySet(QuerySet):
    def annotate_fio(self):
        return self.annotate(
            full_name=Concat("last_name", V(" "), "first_name", V(" "),
                             "patronymic"))

    def fetch_sessions_aggregated_by_children(self) -> QuerySet:
        subquery: Subquery = Subquery(Session.objects.values("child_id", "test_id")
                                      .annotate(started_at=Max("started_at")).values("started_at"))

        return self.annotate_fio().values("full_name").filter(Q(session__started_at__isnull=True) |
                                                              Q(session__started_at__in=subquery)).annotate(
            results=ArrayAgg(Case(When(session__test__name__isnull=False,
                                       then=JSONObject(result=F("session__interpretation_text"),
                                                       score=F("session__score_count"),
                                                       title=F("session__test__name"),
                                                       date=F("session__started_at"))),
                                  default=JSONObject()))).values("id", "full_name", "results") \
            .order_by("full_name")

    def fetch_session_details_aggregated_by_children(self) -> QuerySet:
        subquery: Subquery = Subquery(Session.objects.values("child_id", "test_id")
                                      .annotate(started_at=Max("started_at")).values("started_at"))

        return self.annotate_fio().values("full_name").filter(
            (Q(session__started_at__isnull=True) | Q(session__started_at__in=subquery)) & Q(
                session__test_id=1)).prefetch_related("session_set").prefetch_related(
            "session_set__answer_set").prefetch_related("session_set__answer_set__answervariant_set").annotate(
            results=ArrayAgg(Case(When(session__answer__answervariant__variant__question__name__isnull=False,
                                       then=JSONObject(
                                           score=F("session__answer__answervariant__variant__score"),
                                           title=F("session__answer__answervariant__variant__question__name"))),
                                  default=JSONObject()))).values("id", "results")
