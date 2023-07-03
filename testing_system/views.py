import uuid

from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.forms import inlineformset_factory
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.generic import CreateView, UpdateView, ListView

from children.models import Child
from testing_system.filters import TestFilterSet
from testing_system.forms import TestForm, SessionForm, AnswerForm, AnswerFormSet
from testing_system.models import Test, Question, Session, Answer
from testing_system.permissions import IsNotParentTestMixin
from testing_system.utils import BaseFilterMixin, DynamicFieldsMixin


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


class TestCreateView(IsNotParentTestMixin, TestMixin, CreateView):
    ...


class TestUpdateView(IsNotParentTestMixin, TestMixin, UpdateView):
    ...


class TestListView(TestFilterMixin, DynamicFieldsMixin, ListView):
    context_object_name = "tests"
    model = Test
    template_name = "testing_system/test_list.html"
    fields = ["name", "author", "created_at", "updated_at"]
    paginate_by = settings.DEFAULT_PAGE_SIZE

    def get_ordering(self):
        ordering = ("" if self.request.GET.get("type", "asc") == "asc" else "-") \
                   + self.request.GET.get("ordering", "name")
        return ordering

    def get_context_data(self, *, object_list=None, **kwargs):
        return {
            **super().get_context_data(object_list=object_list, **kwargs),
            "fields": self.get_fields_from_model(),
            "ordering": self.request.GET.get("ordering", "name"),
            "type": self.request.GET.get("type", "asc")
        }


class SessionCreateView(LoginRequiredMixin, CreateView):
    template_name = "testing_system/session_create.html"
    form_class = SessionForm

    def get_context_data(self, **kwargs):
        full_test_info = Test.objects.optimize_for_full_info(test_hash=self.kwargs["uuid"])
        answers_form_set = AnswerFormSet()
        for question in full_test_info.questions.all():
            answers_form_set.forms.append(AnswerForm(prefix=str(uuid.uuid4())[:4], initial={
                "variants": question.variants.all(),
                "question": question.name,
                "type": question.type
            }))

        additional_context = {
            "test_name": full_test_info.name,
            "test_description": full_test_info.description,
            "test_uuid": full_test_info.hash,
            "answers_form_set": answers_form_set,
            "child": get_object_or_404(Child, id=self.request.GET.get("child_id")),
        }
        context = super().get_context_data(**kwargs) | additional_context
        return context


