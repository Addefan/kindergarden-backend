from django.db.models import QuerySet
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, UpdateView, ListView, FormView

from testing_system.filters import TestFilterSet
from testing_system.forms import TestForm
from testing_system.models import Test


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


class FilterMixin:
    def get_filter_backend(self):
        qs: QuerySet = super().get_queryset()
        return TestFilterSet(self.request.GET, qs)

    def get_queryset(self):
        return self.get_filter_backend().qs

    def get_context_data(self, *, object_list=None, **kwargs):
        return {**super().get_context_data(object_list=object_list,
                                           **kwargs),
                "form": self.get_filter_backend().form
                }


class TestCreateView(TestMixin, CreateView):
    ...


class TestUpdateView(TestMixin, UpdateView):
    ...


class TestListView(FilterMixin, ListView):
    context_object_name = "tests"
    model = Test
    template_name = "testing_system/test_list.html"
    fields = ["name", "author", "created_at", "updated_at", ]

    def get_ordering(self):
        ordering = ("" if self.request.GET.get("type", "asc") == "asc" else "-")\
                   + self.request.GET.get("ordering", "name")
        return ordering

    def get_context_data(self, *, object_list=None, **kwargs):
        return {**super().get_context_data(object_list=object_list,
                                           **kwargs),
                "fields": list(map(lambda x: getattr(self.model, x).field, self.fields)),
                "ordering": self.request.GET.get("ordering", "name"),
                "type": self.request.GET.get("type", "asc")
                }
