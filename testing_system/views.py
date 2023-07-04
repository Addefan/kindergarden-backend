import json
from tempfile import NamedTemporaryFile

from django.conf import settings
from django.contrib import messages
from django.http import FileResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, UpdateView, ListView, DetailView

from testing_system.filters import TestFilterSet
from testing_system.forms import TestForm
from testing_system.models import Test, Question, Variant
from testing_system.permissions import IsNotParentTestMixin
from testing_system.serializers import TestExportImportSerializer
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


class TestExportJSONView(DetailView):
    model = Test
    slug_field = "id"
    slug_url_kwarg = "id"
    serializer_class = TestExportImportSerializer

    def get_object(self, queryset=None):
        obj = super().get_object(queryset=queryset)
        serialized_obj = self.serializer_class(obj)
        return serialized_obj.data

    def get(self, request, *args, **kwargs):
        json_string = json.dumps(self.get_object())
        with NamedTemporaryFile(suffix=".json", delete=False) as tmp:
            file_path = tmp.name
            with open(file_path, 'w') as json_file:
                json_file.write(json_string)
        response = FileResponse(open(file_path, 'rb'), as_attachment=True)
        return response


class TestImportJSONView(IsNotParentTestMixin, View):

    def post(self, request):
        json_file = self.request.FILES.get('json_file', None)
        if json_file:
            data = json.load(json_file)
            questions_data = data.pop("questions")
            test = Test.objects.create(name=data["name"], description=data["description"], author=self.request.user)
            for question_data in questions_data:
                if question_data["type"] > 1:
                    continue
                question_type = "select" if question_data["type"] == 0 else "multiselect"
                variants_data = question_data.pop("answers")
                question = Question.objects.create(test=test, type=question_type, name=question_data["name"], order=0)
                for variant_data in variants_data:
                    Variant.objects.create(question=question, text=variant_data["value"], score=0, ind_edu_program_text="")
        else:
            messages.error(request, "Загрузите файл в формате json")

        return redirect("test_list")
