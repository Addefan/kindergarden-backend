from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, UpdateView, ListView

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


class TestCreateView(TestMixin, CreateView):
    ...


class TestUpdateView(TestMixin, UpdateView):
    ...


class TestListView(ListView):
    context_object_name = "tests"
    model = Test
    template_name = "testing_system/test_list.html"
