from django.contrib.postgres.aggregates import ArrayAgg
from django.db.models import QuerySet, F, Case, When, Subquery, Q, Value, FloatField, IntegerField
from django.db.models.expressions import RawSQL
from django.db.models.functions import JSONObject, Cast
from django.db.models.manager import BaseManager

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

    def fetch_session_details_aggregated_by_children(self) -> QuerySet:
        queryset: QuerySet = self.values("session__answer__answervariant__variant__question__id") \
            .annotate(results=ArrayAgg(JSONObject(score=F("session__answer__answervariant__variant__score"),
                                                  child=ConcatWS("last_name",
                                                                 "first_name",
                                                                 "patronymic"),
                                                  ),
                                       ordering=RawSQL(
                                           "JSONB_BUILD_OBJECT('score',  testing_system_variant.score,  'child', "
                                           " Concat_ws(' ',  children_child.last_name,  children_child.first_name,"
                                           " children_child.patronymic)) ->> %s",
                                           params=('child',)))) \
            .values("session__answer__answervariant__variant__question__name",
                    "results")

        for table in queryset.query.alias_map:
            queryset.query.alias_map[table].join_type = "INNER JOIN"

        return queryset
