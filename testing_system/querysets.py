from django.contrib.postgres.aggregates import ArrayAgg
from django.db.models import QuerySet, Sum, Max, F, Window, Subquery, Q
from django.db.models.expressions import RawSQL
from django.db.models.functions import RowNumber, JSONObject

from core.utils.db_utils import ConcatWS


class SessionQuerySet(QuerySet):
    def annotate_full_name(self) -> QuerySet:
        """
        adds new field `credentials` = child.last_name + child.first_name + child.patronymic
        """
        return self.annotate(full_name=ConcatWS("child__last_name", "child__first_name", "child__patronymic"))

    def fetch_sessions_aggregated_by_time(self) -> QuerySet:
        return self.values("child_id", "test_id").annotate(started_at=Max("started_at")).values("started_at")

    def fetch_sessions_aggregated_by_children(self) -> QuerySet:
        subquery: Subquery = Subquery(self.fetch_sessions_aggregated_by_time())

        return (
            self.annotate_full_name()
            .values("full_name")
            .filter(Q(test__is_main=True) & (Q(started_at__isnull=True) | Q(started_at__in=subquery)))
            .annotate(
                results=ArrayAgg(
                    JSONObject(
                        score=F("score_count"),
                        title=F("test__name"),
                        date=F("started_at"),
                    ),
                    ordering=RawSQL(
                        "JSONB_BUILD_OBJECT('score', testing_system_session.score_count, 'title',"
                        " testing_system_test.name, 'date', testing_system_session.started_at)"
                        " ->> %s",
                        params=("title",),
                    ),
                ),
            )
            .values("child_id", "full_name", "results")
        )

    def fetch_session_details_aggregated_by_children(self) -> QuerySet:
        queryset: QuerySet = (
            self.values("answer__answervariant__variant__question__id")
            .annotate(
                results=ArrayAgg(
                    JSONObject(
                        score=F("answer__answervariant__variant__score"),
                        child=ConcatWS("child__last_name", "child__first_name", "child__patronymic"),
                    ),
                    ordering=RawSQL(
                        "JSONB_BUILD_OBJECT('score',  testing_system_variant.score,  'child', "
                        " Concat_ws(' ',  children_child.last_name,  children_child.first_name,"
                        " children_child.patronymic)) ->> %s",
                        params=("child",),
                    ),
                )
            )
            .values("answer__answervariant__variant__question__name", "results")
        )

        for table in queryset.query.alias_map:
            queryset.query.alias_map[table].join_type = "INNER JOIN"

        return queryset

    def fetch_session_conclusions(self) -> QuerySet:
        return (
            self.annotate_full_name()
            .values("full_name", "score_count")
            .order_by(
                RawSQL(
                    " Concat_ws(' ',  children_child.last_name,  children_child.first_name,"
                    " children_child.patronymic)",
                    params=[],
                )
            )
        )

    def fetch_sessions_conclusions(self):
        subquery: Subquery = Subquery(self.fetch_sessions_aggregated_by_time())

        return (
            self.filter(test__is_main=True, started_at__in=subquery)
            .annotate_full_name()
            .values("test_id")
            .annotate(
                results=ArrayAgg(
                    JSONObject(score_count=F("score_count"), full_name=F("full_name")),
                    ordering=RawSQL(
                        " Concat_ws(' ',  children_child.last_name,  children_child.first_name,"
                        " children_child.patronymic)",
                        params=[],
                    ),
                )
            )
            .values("test_id", "test__name", "results")
            .order_by("test__name")
        )


class QuestionQuerySet(QuerySet):
    def prefetch_variants(self, test_id: int) -> QuerySet:
        """
        Prefetches Question's answer variants using test_id for filtering Questions
        """
        return self.prefetch_related("variants").filter(test_id=test_id)

    def get_aggregated_variants(self) -> dict[int, QuerySet]:
        """
        Gets Question's answer variants aggregated by question identifiers
        """
        return {question.id: question.variants.all() for question in self}


class AnswerQuerySet(QuerySet):
    def prefetch_answer_values(self):
        """
        Fetches some Answer instance values in format like:
            question_id: int,
            total_score: float,
            ind_edu_program_text: str,
            answers: List[int]

        Example: <QuerySet [{'variants__question_id': 1, 'total_score': 2.0,
         'ind_edu_program_texts': ['lp', 'av', 'sdsasdad'],
         'answers': [1, 1, 2]}, {'variants__question_id': 2, 'total_score': 2.0,
         'ind_edu_program_texts': ['daf'], 'answers': [5]},
         {'variants__question_id': 3, 'total_score': 4.0, 'ind_edu_program_texts': ['sadasda'], 'answers': [6]}]>
        """
        return (
            self.prefetch_related("variants")
            .values("variants__question_id")
            .annotate(
                total_score=Sum("variants__score"),
                ind_edu_program_texts=ArrayAgg("variants__ind_edu_program_text"),
                interpretation_texts=ArrayAgg("variants__interpretation_text"),
                answers=ArrayAgg("variants__id"),
            )
        )

    def get_aggregated_answers(self) -> dict[int, dict]:
        """parents_parent
        Converts `prefetch_answer_values` method's returned value in convenient format
        """
        answers_queryset = self.prefetch_answer_values()
        answers: dict[int, dict] = {}
        for query in answers_queryset:
            key: int = query.pop("variants__question_id")
            answers[key] = query
        return answers


class InterpretationRangesQuerySet(QuerySet):
    def fetch_interpretation_ranges_levels(self):
        return (
            self.select_related("test")
            .filter(test__is_main=True)
            .annotate(level=Window(expression=RowNumber(), partition_by=[F("test_id")], order_by=[F("score_to")]))
            .values("level", "score_from", "score_to", "test__name")
        )


class YandexFormResultQuerySet(QuerySet):
    def fetch_json_field_values(
        self,
        lookup: str,
        field: str,
    ) -> QuerySet:
        return self.extra(select={lookup: f"answers->>'{field}'"})
