from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from testing_system.forms import TestForm
from testing_system.models import Test


class TestMixin:
    form_class = TestForm
    template_name = "testing_system/test_form.html"
    success_url = reverse_lazy("test_create")   # TODO: should be test page URL
    slug_field = "id"
    slug_url_kwarg = "id"

    def get_queryset(self):
        return Test.objects.all()

    def get_initial(self):
        self.initial["author"] = self.request.user
        return self.initial


class TestCreateView(TestMixin, CreateView):
    ...


class TestUpdateView(TestMixin, UpdateView):
    ...
