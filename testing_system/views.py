from functools import cache

from django.conf import settings
from django.contrib.postgres.aggregates import ArrayAgg
from django.db.models import Sum, IntegerField
from django.db.models.functions import Cast
from django.http import Http404
from django.urls import reverse
from django.views.generic import CreateView, UpdateView, ListView, DetailView

from testing_system.filters import TestFilterSet, SessionFilterSet
from testing_system.forms import TestForm
from testing_system.models import Test, Session, Question
from testing_system.permissions import IsNotParentTestMixin
from testing_system.services.mixins import BaseFilterMixin, DynamicFieldsMixin


class TestMixin:
    form_class = TestForm
    template_name = "testing_system/test_form.html"
    slug_field = "id"
    slug_url_kwarg = "id"

    def get_queryset(self):
        return Test.objects.all()

    def get_success_url(self):
        return reverse("test_update", kwargs={"id": self.object.id})

    def get_initial(self):
        self.initial["author"] = self.request.user
        return self.initial


class TestFilterMixin(BaseFilterMixin):
    filter_set_class = TestFilterSet


class SessionFilterMixin(BaseFilterMixin):
    filter_set_class = SessionFilterSet


class OrderingMixin:
    # override this attributes
    default_ordering_field: str = None

    def get_ordering(self) -> str:
        ordering = ("" if self.request.GET.get("type", "asc") == "asc" else "-") \
                   + self.request.GET.get("ordering", self.default_ordering_field)
        return ordering

    def get_ordering_query_params(self) -> dict[str, str]:
        return {
            "ordering": self.request.GET.get("ordering", "name"),
            "type": self.request.GET.get("type", "asc"),
        }


class TestCreateView(IsNotParentTestMixin, TestMixin, CreateView):
    ...


class TestUpdateView(IsNotParentTestMixin, TestMixin, UpdateView):
    ...


class TestListView(TestFilterMixin, DynamicFieldsMixin, OrderingMixin, ListView):
    context_object_name = "tests"
    model = Test
    template_name = "testing_system/test_list.html"
    fields = ["name", "author", "created_at", "updated_at"]
    default_ordering_field = "name"
    paginate_by = settings.DEFAULT_PAGE_SIZE

    def get_context_data(self, *, object_list=None, **kwargs):
        return {
            **super().get_context_data(object_list=object_list, **kwargs),
            **self.get_ordering_query_params(),
            **self.get_fields_context_data(),
        }


class SessionListView(SessionFilterMixin, DynamicFieldsMixin, OrderingMixin, ListView):
    context_object_name = "sessions"
    model = Session
    template_name = "testing_system/session_list.html"
    fields = ["child", "started_at", "interpretation_text"]
    default_ordering_field = "child"

    def get_queryset(self):
        test_id = self.kwargs.get("id")
        return super(SessionListView, self).get_queryset().filter(test_id=test_id)

    def get_context_data(self, *, object_list=None, **kwargs):
        return {
            **super(SessionListView, self).get_context_data(object_list=object_list, **kwargs),
            **self.get_ordering_query_params(),
            **self.get_fields_context_data(),
        }


class SessionDetailView(DynamicFieldsMixin, DetailView):
    context_object_name = "session"
    model = Session
    template_name = "testing_system/session_detail.html"
    fields = ["child", "started_at", "test", "score_count"]

    @cache
    def get_object(self, queryset=None):
        test_id: int = self.kwargs.get("test_id")
        session_id: int = self.kwargs.get("session_id")

        try:
            session = self.model.objects.prefetch_related("answer_set").get(test_id=test_id,
                                                                            id=session_id)
        except self.model.DoesNotExist:
            raise Http404()
        else:
            return session

    def get_questions(self):
        return Question.objects.prefetch_related("variant_set").filter(test_id=self.object.test.id)

    def get_answers(self):
        answers_queryset = self.get_object().answer_set.select_related("variant").values(
            "variant__question_id").annotate(total_score=Sum("variant__score"), ind_edu_program_texts=ArrayAgg("ind_edu_program_text"), answers=ArrayAgg("variant_id"))
        answers: dict[int, dict] = {}
        for query in answers_queryset:
            key: int = query.pop("variant__question_id")
            answers[key] = query
        return answers

    def get_context_data(self, **kwargs):
        return {
            **super(SessionDetailView, self).get_context_data(**kwargs),
            **self.get_fields_context_data(),
            "questions": self.get_questions(),
            "answers": self.get_answers(),
        }
