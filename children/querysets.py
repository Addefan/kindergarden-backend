from django.contrib.postgres.aggregates import ArrayAgg
from django.db.models import QuerySet, F, Case, When, Subquery, Q
from django.db.models.functions import JSONObject

from core.utils.db_utils import ConcatWS
from testing_system.models import Session


class ChildQuerySet(QuerySet):
    def annotate_full_name(self):
        return self.annotate(
            full_name=ConcatWS("last_name", "first_name",
                               "patronymic")).values("full_name")

    def fetch_sessions_aggregated_by_children(self) -> QuerySet:
        subquery: Subquery = Subquery(Session.objects.fetch_sessions_aggregated_by_time())

        return self.annotate_full_name().filter(Q(session__started_at__isnull=True) |
                                                Q(session__started_at__in=subquery)).annotate(
            results=ArrayAgg(Case(When(session__test__name__isnull=False,
                                       then=JSONObject(result=F("session__interpretation_text"),
                                                       score=F("session__score_count"),
                                                       title=F("session__test__name"),
                                                       date=F("session__started_at"))),
                                  default=JSONObject()))).values("id", "full_name", "results")

    def fetch_session_details_aggregated_by_children(self, test_id: int) -> QuerySet:
        subquery: Subquery = Subquery(Session.objects.fetch_sessions_aggregated_by_time())

        return self.annotate_full_name().filter(
            (Q(session__started_at__isnull=True) | Q(session__started_at__in=subquery)) & Q(
                session__test_id=test_id)).annotate(
            results=ArrayAgg(Case(When(session__answer__answervariant__variant__question__name__isnull=False,
                                       then=JSONObject(
                                           score=F("session__answer__answervariant__variant__score"),
                                           title=F("session__answer__answervariant__variant__question__name"))),
                                  default=JSONObject()))).values("id", "results", "full_name",
                                                                 "session__interpretation_text",
                                                                 "session__score_count")
