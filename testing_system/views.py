from django.conf import settings
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.generic import CreateView, UpdateView, ListView, DetailView

from testing_system.filters import TestFilterSet, SessionFilterSet
from testing_system.forms import TestForm
from testing_system.models import Test, Session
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
    def get_ordering(self) -> str:
        ordering = ("" if self.request.GET.get("type", "asc") == "asc" else "-") \
                   + self.request.GET.get("ordering", "name")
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

    def get_context_data(self, *, object_list=None, **kwargs):
        return {
            **super(SessionListView, self).get_context_data(object_list=object_list, **kwargs),
            **self.get_ordering_query_params(),
            **self.get_fields_context_data(),
        }


class SessionDetailView(DetailView):
    context_object_name = "session"
    model = Session
    template_name = "testing_system/session_detail.html"

    def get_object(self, queryset=None):
        test_id: int = self.kwargs.get("test_id")
        session_id: int = self.kwargs.get("session_id")

        return get_object_or_404(Session, test_id=test_id, id=session_id)
