import json

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet
from django.forms import inlineformset_factory
from django.http import QueryDict, HttpRequest
from django.shortcuts import redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, UpdateView, ListView, DetailView, FormView
from rest_framework.authtoken.models import Token

from children.models import Child
from testing_system.filters import TestFilterSet
from testing_system.forms import TestForm, SessionForm, AnswerForm, BaseAnswerFormSet, FileForm
from testing_system.models import Test, Session, Answer
from testing_system.permissions import IsNotParentTestMixin
from testing_system.serializers import TestExportImportSerializer
from testing_system.services import create_questions_dict, get_current_datetime, prepare_and_create_session, download_json, import_json
from testing_system.utils import BaseFilterMixin, DynamicFieldsMixin
from users.enums import BaseUserRole


class LoginCheckView(View):
    def get(self, request: HttpRequest, *args, **kwargs):
        token = request.GET.get("token", None)
        if token:
            token_object = Token.objects.filter(key=token).first()
            if token_object and token_object.user.role != BaseUserRole.PARENT:
                return redirect("test_list")

        return redirect("/")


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

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.object = None

    def get_queryset(self):
        return Session.objects.all()

    def get_success_url(self):
        # there should be sessions list page
        return reverse("test_list")

    @classmethod
    def create_formset(cls, questions: QuerySet, data: QueryDict = None):
        questions_number = len(questions)
        form_set_class = inlineformset_factory(Session, Answer, form=AnswerForm, fields=("variants",),
                                               formset=BaseAnswerFormSet, extra=questions_number,
                                               max_num=questions_number)
        formset = form_set_class(form_kwargs={"questions": create_questions_dict(questions)}, data=data)
        return formset

    def get_context_data(self, form=None, formset=None, child=None, **kwargs):
        full_test_info = Test.objects.get_test_with_full_info(test_hash=self.kwargs["uuid"])
        child = Child.objects.filter(pk=self.request.GET.get("child_id")).first() if not child else child

        form = SessionForm(
            data={"test": full_test_info.id, "started_at": get_current_datetime(), "child": child}
        ) if not form else form
        answer_formset = self.create_formset(questions=full_test_info.questions.all()) if not formset else formset

        additional_context = {
            "form": form,
            "test_name": full_test_info.name,
            "test_description": full_test_info.description,
            "test_uuid": full_test_info.hash,
            "answer_form_set": answer_formset,
            "child": child,
        }
        context = super().get_context_data(**kwargs) | additional_context
        return context

    def post(self, request, *args, **kwargs):
        form = self.get_form(self.get_form_class())
        full_test_info = Test.objects.get_test_with_full_info(test_hash=self.kwargs["uuid"])
        answer_formset = self.create_formset(questions=full_test_info.questions.all(), data=request.POST)

        if form.is_valid() and answer_formset.is_valid():
            return self.form_valid(form, answer_formset)
        else:
            return self.form_invalid(form, answer_formset)

    def form_valid(self, form=SessionForm, formset=None):
        self.object = form.save(commit=False)
        prepare_and_create_session(session=self.object, formset=formset)

        return redirect(self.get_success_url())

    def form_invalid(self, form=SessionForm, formset=None):
        return self.render_to_response(
            self.get_context_data(
                form=form,
                formset=formset,
                child=form.cleaned_data["child"],
            )
        )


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
