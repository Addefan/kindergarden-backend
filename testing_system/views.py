import json

from django.conf import settings
from django.contrib import messages
from django.urls import reverse
from django.views.generic import CreateView, UpdateView, ListView, DetailView, FormView

from testing_system.filters import TestFilterSet
from testing_system.forms import TestForm, FileForm
from testing_system.models import Test
from testing_system.permissions import IsNotParentTestMixin
from testing_system.serializers import TestExportImportSerializer
from testing_system.services import download_json, import_json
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

    def get(self, request, *args, **kwargs):
        serialized_obj = self.serializer_class(self.get_object())
        return download_json(serialized_obj.data)


class TestImportJSONView(IsNotParentTestMixin, FormView):
    form_class = FileForm
    template_name = "testing_system/import_form.html"

    def get_success_url(self):
        return reverse("import_json")

    def form_valid(self, form):
        json_file = self.request.FILES.get('json_file', None)
        data = json.load(json_file)
        is_loaded_successfully = import_json(data, self.request.user)
        if is_loaded_successfully:
            messages.success(self.request, "Файл загружен")
        else:
            messages.error(self.request, "Не удалось загрузить документ. Проверьте, что загружаете необходимый файл.")
        return super().form_valid(form)
