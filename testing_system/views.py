import json
import operator
from functools import cache
from io import BytesIO
from urllib.parse import urlencode, quote

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import QuerySet, Case, When, Q, Prefetch, Subquery
from django.forms import inlineformset_factory
from django.http import QueryDict, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.shortcuts import redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, UpdateView, ListView, DetailView, FormView, DeleteView
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status, viewsets, mixins
from rest_framework.exceptions import ValidationError
from rest_framework.generics import GenericAPIView, ListAPIView, RetrieveAPIView, CreateAPIView
from rest_framework.mixins import RetrieveModelMixin, ListModelMixin, CreateModelMixin
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from children.forms import ChildForm
from children.models import Child
from core.defaults.permissions import IsParent
from core.utils.db_utils import ConcatWS
from kindergarten.models import Group
from staff.models import Specialist
from staff.services import check_specialist
from testing_system.enums import AgeRanges
from testing_system.filters import (
    TestFilterSet,
    SessionFilterSet,
    TestChildFilter,
    AuthTokenCheckFilter,
    SessionAggregatedByChildFilter,
    SessionFilterBackend,
    RadarChartChildFilter,
)
from testing_system.forms import (
    TestForm,
    SessionForm,
    AnswerForm,
    BaseAnswerFormSet,
    FileForm,
    SelectChildForm,
    SelectGroupForm,
)
from testing_system.mappings import months_generalization
from testing_system.mixins import (
    BaseFilterOrderingMixin,
    PaginationMixin,
    DynamicFieldsMixin,
    SelectGroupMixin,
    SelectChildMixin,
)
from testing_system.models import Test, Session, Answer, Question, InterpretationRanges
from testing_system.permissions import (
    IsChildParentTestMixin,
    is_not_parent_test,
    IsSpecialistTestMixin,
    IsInSpecialistGroupPermission,
)
from testing_system.permissions import IsNotParentTestMixin
from testing_system.querysets import QuestionQuerySet
from testing_system.serializers import (
    TestExportImportSerializer,
    QuestionSerializer,
    InterpretationRangesSerializer,
    TestListSerializer,
    SessionListAggregatedByChildSerializer,
    SessionDetailAggregatedByChildSerializer,
    TestSerializer,
    GroupedByTestRadarChartSessionSerializer,
    SessionConclusionSerializer,
    SessionListConclusionSerializer,
    YandexFormResultCreateSerializer,
)
from testing_system.services import (
    create_questions_dict,
    get_current_datetime,
    prepare_and_create_session,
    download_json,
    import_json,
    download_docx,
)
from testing_system.services.docs import download_text_docx, download_xlsx, create_conclusions_docx
from testing_system.services.utils import login_user


class LoginCheckView(GenericAPIView):
    filter_backends = (AuthTokenCheckFilter,)
    permission_classes = []

    @swagger_auto_schema(
        manual_parameters=[openapi.Parameter("token", openapi.IN_QUERY, description="", type=openapi.TYPE_STRING)]
    )
    def get(self, request, *args, **kwargs):
        is_login = login_user(request)
        if is_login:
            return redirect(request.GET.get("next") or "test_list")
        return redirect("/")


class AuthUserView(GenericAPIView):
    filter_backends = (AuthTokenCheckFilter,)
    permission_classes = []

    @swagger_auto_schema(
        manual_parameters=[openapi.Parameter("token", openapi.IN_QUERY, description="", type=openapi.TYPE_STRING)]
    )
    def get(self, request, *args, **kwargs):
        next_url = request.GET.get("next", "/")
        is_login = login_user(request)
        if is_login:
            return redirect(next_url)
        return redirect(f"{settings.LOGIN_URL}?next={next_url}")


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


class TestCreateView(LoginRequiredMixin, IsNotParentTestMixin, TestMixin, CreateView):
    ...


class TestUpdateView(LoginRequiredMixin, IsNotParentTestMixin, TestMixin, UpdateView):
    ...


class TestListView(
    LoginRequiredMixin, IsNotParentTestMixin, TestFilterOrderingMixin, DynamicFieldsMixin, PaginationMixin, ListView
):
    context_object_name = "tests"
    model = Test
    template_name = "testing_system/test_list.html"
    fields = ["name", "author", "created_at", "updated_at"]
    paginate_by = settings.DEFAULT_PAGE_SIZE

    def get_context_data(self, *, object_list=None, **kwargs):
        return {
            **super().get_context_data(object_list=object_list, **kwargs),
            **self.get_fields_context_data(),
            **self.get_query_params(),
        }


class TestDeleteView(LoginRequiredMixin, IsNotParentTestMixin, TestMixin, DeleteView):
    def get_success_url(self):
        return reverse("test_list")


class SessionListView(
    LoginRequiredMixin, IsNotParentTestMixin, SessionFilterOrderingMixin, DynamicFieldsMixin, PaginationMixin, ListView
):
    context_object_name = "sessions"
    model = Session
    template_name = "testing_system/session_list.html"
    fields = ["child.group", "child", "started_at", "interpretation_text"]

    def get_queryset(self):
        test_id = self.kwargs.get("id")
        queryset = (
            super(SessionListView, self)
            .get_queryset()
            .select_related("child")
            .select_related("child__group")
            .filter(test_id=test_id)
        )
        specialist = check_specialist(self.request.user)
        if specialist:
            return queryset.filter(child__group__in=specialist.group_set.all())
        return queryset

    def get_context_data(self, *, object_list=None, **kwargs):
        return {
            **super(SessionListView, self).get_context_data(object_list=object_list, **kwargs),
            **self.get_fields_context_data(),
            **self.get_query_params(),
            "is_row_as_link": True,
        }


class TestExternalListView(DynamicFieldsMixin, DetailView):
    context_object_name = "session"
    model = Session
    template_name = "testing_system/tests_external.html"
    fields = ["child", "started_at", "test", "score_count"]

    @cache
    def get_object(self, queryset=None):
        test_id: int = self.kwargs.get("test_id")
        session_id: int = self.kwargs.get("session_id")
        session_queryset: QuerySet = self.model.objects.prefetch_related("answer_set")
        return get_object_or_404(session_queryset, test_id=test_id, id=session_id)

    def get_context_data(self, **kwargs) -> dict:
        prefetched_variants: QuestionQuerySet = Question.objects.prefetch_variants(self.object.test.id)
        session_context_data: dict = {
            "questions": prefetched_variants,
            "answers": self.get_object().answer_set.get_aggregated_answers(),
            "variants": prefetched_variants.get_aggregated_variants(),
        }

        return {
            **super(TestExternalListView, self).get_context_data(**kwargs),
            **self.get_fields_context_data(),
            **session_context_data,
        }


class SessionDetailView(LoginRequiredMixin, IsNotParentTestMixin, DynamicFieldsMixin, DetailView):
    context_object_name = "session"
    model = Session
    template_name = "testing_system/session_detail.html"
    fields = ["child", "started_at", "test", "score_count"]

    @cache
    def get_object(self, queryset=None):
        test_id: int = self.kwargs.get("test_id")
        session_id: int = self.kwargs.get("session_id")
        session_queryset: QuerySet = self.model.objects.prefetch_related("answer_set")
        specialist = check_specialist(self.request.user)
        if specialist:
            session_queryset = session_queryset.filter(child__group__in=specialist.group_set.all())
        return get_object_or_404(session_queryset, test_id=test_id, id=session_id)

    def get_context_data(self, **kwargs) -> dict:
        prefetched_variants: QuestionQuerySet = Question.objects.prefetch_variants(self.object.test.id)
        session_context_data: dict = {
            "questions": prefetched_variants,
            "answers": self.get_object().answer_set.get_aggregated_answers(),
            "variants": prefetched_variants.get_aggregated_variants(),
        }

        return {
            **super(SessionDetailView, self).get_context_data(**kwargs),
            **self.get_fields_context_data(),
            **session_context_data,
        }


class SessionCreateView(CreateView):
    template_name = "testing_system/session_create.html"
    form_class = SessionForm

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.object = None

    def get_queryset(self):
        return Session.objects.all()

    def get_success_url(self):
        if self.request.user.is_authenticated:
            return self.get_success_url_users()
        else:
            return self.get_success_url_external()

    def get_success_url_users(self):
        return reverse("session_list", args=(self.object.test.id,))

    def get_success_url_external(self):
        return reverse("tests_external", args=(self.object.test.id, self.object.id))

    @classmethod
    def create_formset(cls, questions: QuerySet, data: QueryDict = None):
        questions_number = len(questions)
        form_set_class = inlineformset_factory(
            Session,
            Answer,
            form=AnswerForm,
            fields=("variants",),
            formset=BaseAnswerFormSet,
            extra=questions_number,
            max_num=questions_number,
        )
        formset = form_set_class(form_kwargs={"questions": create_questions_dict(questions)}, data=data)
        return formset

    def get_context_data(self, form=None, formset=None, child=None, **kwargs):
        additional_context = {}

        child_id = self.request.GET.get("child_id")
        if not child_id:
            additional_context |= {
                "child_id_error": "Данные о ребенке не были переданы (параметр 'child_id')",
            }
        else:
            full_test_info = Test.objects.get_test_with_full_info_by_hash(test_hash=self.kwargs["uuid"])
            child = Child.objects.filter(pk=child_id).first() if not child else child

            form = (
                SessionForm(data={"test": full_test_info.id, "started_at": get_current_datetime(), "child": child})
                if not form
                else form
            )
            answer_formset = self.create_formset(questions=full_test_info.questions.all()) if not formset else formset

            additional_context |= {
                "form": form,
                "test_name": full_test_info.name,
                "test_description": full_test_info.description,
                "test_uuid": full_test_info.hash,
                "answer_form_set": answer_formset,
                "child": child,
            }

        context = super().get_context_data(**kwargs) | additional_context | {"is_header_required": "false"}
        return context

    def post(self, request, *args, **kwargs):
        form = self.get_form(self.get_form_class())
        full_test_info = Test.objects.get_test_with_full_info_by_hash(test_hash=self.kwargs["uuid"])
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


class TestExportJSONView(LoginRequiredMixin, IsNotParentTestMixin, DetailView):
    model = Test
    slug_field = "id"
    slug_url_kwarg = "id"
    serializer_class = TestExportImportSerializer

    def get_queryset(self):
        return self.model.objects.prefetch_related("questions", "questions__variants")

    def get(self, request, *args, **kwargs):
        serialized_obj = self.serializer_class(self.get_object())
        return download_json(serialized_obj.data)


class TestImportJSONView(LoginRequiredMixin, IsNotParentTestMixin, FormView):
    form_class = FileForm
    template_name = "testing_system/import_form.html"

    def get_success_url(self):
        return reverse("import_json")

    def form_valid(self, form):
        json_file = self.request.FILES.get("json_file", None)
        data = json.load(json_file)
        is_loaded_successfully = import_json(data, self.request.user)
        if is_loaded_successfully:
            messages.success(self.request, "Файл загружен")
        else:
            messages.error(self.request, "Не удалось загрузить документ. Проверьте, что загружаете необходимый файл.")
        return super().form_valid(form)


class TestExportDocxView(LoginRequiredMixin, IsNotParentTestMixin, View):
    def get(self, request, *args, **kwargs):
        full_test_info = Test.objects.get_test_with_full_info_by_id(test_id=self.kwargs["id"])
        return download_docx(full_test_info)


@user_passes_test(lambda user: is_not_parent_test(user))
@login_required
def download_test_answers(request, test_id):
    test = Test.objects.get(id=test_id)
    file_name = test.slug if test.slug else test.id

    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    response["Content-Disposition"] = f'attachment; filename="{file_name}_answers.xlsx"'

    specialist = check_specialist(request.user)

    workbook = download_xlsx(test, specialist)
    workbook.save(response)

    return response


class QuestionViewSet(viewsets.ModelViewSet, LoginRequiredMixin):
    serializer_class = QuestionSerializer
    permission_classes = [~IsParent]

    def get_queryset(self):
        return Question.objects.prefetch_related(Prefetch("variants")).filter(test_id=self.kwargs.get("test_id"))

    def create(self, request, *args, **kwargs):
        test_id = self.kwargs.get("test_id")
        request.data["test_id"] = test_id
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class CreateTestQuestionsView(LoginRequiredMixin, IsNotParentTestMixin, View):
    def get(self, request, *args, **kwargs):
        test_id = self.kwargs["test_id"]
        return render(request, "testing_system/test_questions_create.html", context={"test_id": test_id})


class InterpretationRangesViewSet(viewsets.ModelViewSet, LoginRequiredMixin):
    serializer_class = InterpretationRangesSerializer
    permission_classes = [~IsParent]

    def get_queryset(self):
        return InterpretationRanges.objects.filter(test_id=self.kwargs.get("test_id"))


class TestResultsView(LoginRequiredMixin, IsChildParentTestMixin, ListView):
    context_object_name = "tests"
    template_name = "testing_system/tests_results.html"

    def get_queryset(self):
        return Test.objects.only("name").get_test_with_sessions(child_id=self.request.GET.get("child_id"))


class ChildIdParamCheckingMixin:
    def check_child_id(self):
        child_id = self.request.query_params.get("child_id", None)
        if not child_id:
            raise ValidationError({"child_id": "query parameter is required"})
        elif not Child.objects.filter(id=child_id).exists():
            raise ValidationError({"child_id": f"no child with id={child_id}"})

        return child_id

    def filter_queryset(self, queryset):
        return queryset


class TestViewSet(ChildIdParamCheckingMixin, mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = TestListSerializer
    filter_backends = (TestChildFilter,)

    def get_queryset(self):
        child_id = self.check_child_id()

        passed_tests = Session.objects.filter(child_id=child_id).values_list("test_id", flat=True).distinct()
        return Test.objects.annotate(is_passed=Case(When(id__in=passed_tests, then=True), default=False)).all()

    def filter_queryset(self, queryset):
        return self.get_queryset()


class AggregatedByChildSessionViewSet(ListModelMixin, RetrieveModelMixin, GenericViewSet):
    """
    Returns a list of all sessions aggregated by children either session details aggregated by children.
    """

    permission_classes = (IsInSpecialistGroupPermission,)
    filter_backends = (SessionFilterBackend,)
    filterset_class = SessionAggregatedByChildFilter
    lookup_field = "session__test"
    model = Session

    def get_serializer_class(self):
        if self.action == "retrieve":
            return SessionDetailAggregatedByChildSerializer

        return SessionListAggregatedByChildSerializer

    def get_queryset(self):
        if self.action == "retrieve":
            return self.model.objects.prefetch_related(
                Prefetch("child"),
                Prefetch("answer_set"),
                Prefetch("answer_set__answervariant_set"),
                Prefetch("answer_set__variant_set"),
                Prefetch("answer_set__variant_set__question_set"),
            )

        return self.model.objects.prefetch_related(Prefetch("child"), Prefetch("test"))

    def get_serializer_context(self):
        return super(AggregatedByChildSessionViewSet, self).get_serializer_context() | {
            "interpretation_levels": InterpretationRanges.objects.fetch_interpretation_ranges_levels(),
        }

    def get_object(self):
        return self.filter_queryset(self.get_queryset())

    def retrieve(self, request, *args, **kwargs):
        instance = (
            self.get_object()
            .fetch_session_details_aggregated_by_children()
            .order_by("answer__answervariant__variant__question__order")
        )
        serializer = self.get_serializer(instance, many=True)
        return Response(serializer.data)

    def list(self, request, *args, **kwargs):
        queryset = (
            self.filter_queryset(self.get_queryset()).fetch_sessions_aggregated_by_children().order_by("full_name")
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class SessionConclusionViewSet(RetrieveModelMixin, ListModelMixin, GenericViewSet):
    """
    Returns a list of diagnostics conclusions
    """

    permission_classes = (IsInSpecialistGroupPermission,)
    filter_backends = (SessionFilterBackend,)
    filterset_class = SessionAggregatedByChildFilter
    lookup_field = "test"
    model = Session

    def get_serializer_class(self):
        if self.action == "retrieve":
            return SessionConclusionSerializer

        return SessionListConclusionSerializer

    def get_queryset(self):
        if self.action == "retrieve":
            subquery: Subquery = Subquery(Session.objects.fetch_sessions_aggregated_by_time())

            return (
                self.model.objects.filter(started_at__in=subquery, test_id=self.kwargs[self.lookup_field])
                .select_related("child")
                .fetch_session_conclusions()
            )

        return (
            self.model.objects.select_related("child").prefetch_related(Prefetch("test")).fetch_sessions_conclusions()
        )

    def get_serializer_context(self):
        filter_conditions = Q(test__is_main=True)
        context = super(SessionConclusionViewSet, self).get_serializer_context()

        if self.action == "retrieve":
            filter_conditions &= Q(test=self.kwargs.get(self.lookup_field))
        context.update(
            {
                "interpretation_levels": InterpretationRanges.objects.filter(
                    filter_conditions
                ).fetch_interpretation_ranges_levels(),
            }
        )

        return context

    def get_object(self):
        return self.filter_queryset(self.get_queryset())

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, many=True)
        return Response(serializer.data)


class DiagnosticsListAPIView(ListAPIView):
    """
    Returns a list of all main diagnotics (Test model)
    """

    queryset = Test.objects.order_by("name").filter(is_main=True)
    serializer_class = TestSerializer


class SubjectAreasView(View):
    def get(self, request):
        child_id = request.session.get("child_id")
        if child_id is None:
            return redirect("external")

        child = Child.objects.get(id=child_id)

        tests = Test.objects.filter(is_main=True)

        tests_data = [
            {
                "url": reverse("session_create", kwargs={"uuid": test.hash}) + f"?child_id={child_id}",
                "test_name": test.name,
            }
            for test in tests
        ]

        context = {
            "tests": tests_data,
            "child": child,
        }

        return render(request, "testing_system/subject_areas.html", context)


def external(request):
    return render(request, "testing_system/external.html", {"age_ranges": map(operator.attrgetter("value"), AgeRanges)})


def external_child(request):
    form = ChildForm()
    child_id = request.session.get("child_id")
    if child_id is not None:
        return redirect("subject_areas")
    if request.method == "POST":
        form = ChildForm(request.POST)
        if form.is_valid():
            child = form.save()
            request.session["child_id"] = child.id
            return redirect("subject_areas")

    return render(request, "testing_system/external_child.html", {"form": form})


class ChildSessionsRadarChartView(ChildIdParamCheckingMixin, GenericAPIView):
    serializer_class = GroupedByTestRadarChartSessionSerializer
    filter_backends = [RadarChartChildFilter]

    def get_queryset(self):
        child_id = self.check_child_id()

        # add 'Q(started_at__month__in=[5, 9, 12]' if it's the only needed months
        queryset = (
            Session.objects.filter(Q(child_id=child_id) & Q(test__is_main=True))
            .select_related("test")
            .prefetch_related(
                Prefetch(
                    "test__interpretation_ranges", queryset=InterpretationRanges.objects.order_by("score_to").all()
                )
            )
            .order_by("test__name", "-started_at")
        )

        return queryset

    @swagger_auto_schema(
        manual_parameters=[openapi.Parameter("child_id", openapi.IN_QUERY, description="", type=openapi.TYPE_NUMBER)]
    )
    def get(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        splitted_sessions = {}
        for session in queryset:
            name = session.test.name
            for month_generalization in months_generalization:
                if session.started_at.month in months_generalization[month_generalization]:
                    month = month_generalization  # getting month generalization (one of three)

            splitted_sessions.setdefault(name, {})
            splitted_sessions[name].setdefault(month, [])
            for i, inter_range in enumerate(session.test.interpretation_ranges.all()):
                if inter_range.score_from <= session.score_count <= inter_range.score_to:
                    session.level = i + 1
                    break
            splitted_sessions[name][month].append(session)

        result = []
        for test_name in splitted_sessions:
            month_grouped = []
            for month in splitted_sessions[test_name]:
                month_grouped.append({"month": month, "sessions": splitted_sessions[test_name][month]})
            result.append({"test_name": test_name, "sessions_grouped_by_month": month_grouped})
        result = self.get_serializer_class()(many=True, instance=result)

        return Response(result.data)


def download_session_results(request, session_id, kwargs):
    queryset = Session.objects
    specialist = check_specialist(request.user)
    if specialist:
        queryset = queryset.filter(child__group__in=specialist.group_set.all())
    session = get_object_or_404(queryset, id=session_id)
    return download_text_docx(request, session_id, **kwargs)


def download_interpretation_docx(request, session_id):
    parameters = {"heading": "Заключение", "content_field": "interpretation_text", "filename_prefix": "interpretation"}
    return download_session_results(request, session_id, parameters)


@api_view(["GET"])
@permission_classes([AllowAny])
def download_ind_edu_program_text_docx(request, session_id):
    session = get_object_or_404(Session, id=session_id)
    response = download_text_docx(
        request, session_id, "Индивидуальная программа развития", "ind_edu_program_text", "ind_edu_program_text"
    )
    return response


class ChildConclusionAPIView(RetrieveAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Session.objects.filter(Q(child_id=self.kwargs.get("id")) & Q(test__is_main=True)).prefetch_related(
            "test",
            "test__questions",
            "test__questions__variants",
            "answer_set__answervariant_set",
            "answer_set__answervariant_set__variant__question",
        )

    def get(self, request, *args, **kwargs):
        child = Child.objects.filter(id=self.kwargs.get("id")).first()
        if not child:
            raise ValidationError({"id": "Неправильный ID ребенка"})

        sessions = self.get_queryset()
        conclusions_bytesio: BytesIO = create_conclusions_docx(child=child, sessions=sessions)

        filename = f"Заключение [{child.last_name} {child.first_name}].docx"
        response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
        response["Content-Disposition"] = f"attachment; filename*=utf-8''{quote(filename)}"
        response.write(conclusions_bytesio.getvalue())

        return response


class SelectGroupView(IsSpecialistTestMixin, SelectGroupMixin, ListView, FormView):
    model = Group
    context_object_name = "groups"
    template_name = "testing_system/select_group_form.html"
    form_class = SelectGroupForm

    def get_queryset(self):
        return self.model.objects.prefetch_related("specialists").filter(
            specialists=Specialist.objects.get(user=self.request.user)
        )

    def post(self, request, *args, **kwargs):
        return redirect(
            reverse("select_child")
            + "?"
            + urlencode({"group": self.request.POST.get("group"), "test": self.request.POST.get("test")})
        )


class SelectChildView(IsSpecialistTestMixin, SelectChildMixin, ListView, FormView):
    model = Child
    context_object_name = "children"
    template_name = "testing_system/select_child_form.html"
    form_class = SelectChildForm

    def get_queryset(self):
        return self.model.objects.filter(group=self.request.GET.get("group")).annotate(
            full_name=ConcatWS("last_name", "first_name", "patronymic")
        )

    def post(self, request, *args, **kwargs):
        return redirect(
            reverse("session_create", args=(self.request.POST.get("test"),))
            + "?"
            + urlencode({"child_id": self.request.POST.get("child")})
        )


class YandexFormResultCreateViewSet(CreateModelMixin, viewsets.GenericViewSet):
    permission_classes = [AllowAny]
    serializer_class = YandexFormResultCreateSerializer
