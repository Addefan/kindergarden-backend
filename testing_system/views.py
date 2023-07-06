from functools import cache

from django.conf import settings
from django.db.models import QuerySet
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.generic import CreateView, UpdateView, ListView, DetailView

from testing_system.filters import TestFilterSet, SessionFilterSet
from testing_system.forms import TestForm
from testing_system.mixins import DynamicFieldsMixin, BaseFilterOrderingMixin, PaginationMixin
from testing_system.models import Test, Session, Question
from testing_system.permissions import IsNotParentTestMixin
from testing_system.querysets import QuestionQuerySet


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


class TestFilterOrderingMixin(BaseFilterOrderingMixin):
    filter_set_class = TestFilterSet


class SessionFilterOrderingMixin(BaseFilterOrderingMixin):
    filter_set_class = SessionFilterSet


class TestCreateView(IsNotParentTestMixin, TestMixin, CreateView):
    ...


class TestUpdateView(IsNotParentTestMixin, TestMixin, UpdateView):
    ...


class TestListView(TestFilterOrderingMixin, DynamicFieldsMixin, PaginationMixin, ListView):
    context_object_name = "tests"
    model = Test
    template_name = "testing_system/test_list.html"
    fields = ["name", "author", "created_at", "updated_at"]
    default_ordering_field = "name"

    def get_context_data(self, *, object_list=None, **kwargs):
        return {
            **super().get_context_data(object_list=object_list, **kwargs),
            **self.get_fields_context_data(),
            **self.get_query_params(),
        }


class SessionListView(SessionFilterOrderingMixin, DynamicFieldsMixin, PaginationMixin, ListView):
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
            **self.get_fields_context_data(),
            **self.get_query_params(),
            "is_row_as_link": True,
        }


class SessionDetailView(IsNotParentTestMixin, DynamicFieldsMixin, DetailView):
    context_object_name = "session"
    model = Session
    template_name = "testing_system/session_detail.html"
    fields = ["child", "started_at", "test", "score_count"]

    @cache
    def get_object(self, queryset=None):
        test_id: int = self.kwargs.get("test_id")
        session_id: int = self.kwargs.get("session_id")
        session_queryset: QuerySet = self.model.objects.prefetch_related("answer_set")
        return get_object_or_404(session_queryset, test_id=test_id, id=session_id)

    def get_context_data(self, **kwargs) -> dict:
        prefetched_variants: QuestionQuerySet = Question.objects.prefetch_variants(self.object.test.id)
        session_context_data: dict = {"questions": prefetched_variants,
                                      "answers": self.get_object().answer_set.get_aggregated_answers(),
                                      "variants": prefetched_variants.get_aggregated_variants()}

        return {
            **super(SessionDetailView, self).get_context_data(**kwargs),
            **self.get_fields_context_data(),
            **session_context_data,
        }
