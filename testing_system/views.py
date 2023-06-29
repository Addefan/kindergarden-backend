from django.urls import reverse_lazy
from django.views.generic import CreateView

from testing_system.forms import TestForm


class TestCreateView(CreateView):
    form_class = TestForm
    template_name = "testing_system/test_form.html"
    success_url = reverse_lazy("test_create")

    def get_initial(self):
        self.initial["author"] = self.request.user
        return self.initial
