"""testing_system URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path, reverse_lazy, include
from django.views.generic import RedirectView
from rest_framework.routers import SimpleRouter

from testing_system.views import (
    TestCreateView,
    TestUpdateView,
    TestListView,
    TestExternalListView,
    SessionListView,
    SessionDetailView,
    TestExportJSONView,
    TestExportDocxView,
    TestImportJSONView,
    SessionCreateView,
    download_test_answers,
    CreateTestQuestionsView,
    QuestionViewSet,
    InterpretationRangesViewSet,
    TestResultsView,
    LoginCheckView,
    TestViewSet,
    AuthUserView,
    AggregatedByChildSessionViewSet,
    DiagnosticsListAPIView,
    TestDeleteView,
    SubjectAreasView,
    external,
    external_child,
    ChildSessionsRadarChartView,
    SessionConclusionViewSet,
    download_interpretation_docx,
    download_ind_edu_program_text_docx,
    SelectGroupView,
    SelectChildView,
    ChildConclusionAPIView,
    YandexFormResultCreateViewSet,
)

question_router = SimpleRouter()
question_router.register(r"questions", QuestionViewSet, basename="question")

range_router = SimpleRouter()
range_router.register(r"ranges", InterpretationRangesViewSet, basename="range")

test_router = SimpleRouter()
test_router.register(r"tests", TestViewSet, basename="test")
test_router.register(r"sessions", AggregatedByChildSessionViewSet, basename="sessions")
test_router.register(r"conclusions", SessionConclusionViewSet, basename="conclusions")
test_router.register(r"yf/results", YandexFormResultCreateViewSet, basename="yandexform_results")

urlpatterns = [
    path("", RedirectView.as_view(url=reverse_lazy("test_list")), name="main"),
    path("login/", LoginCheckView.as_view(), name="login_check"),
    path("auth/", AuthUserView.as_view(), name="auth_user"),
    path("tests/", TestListView.as_view(), name="test_list"),
    path("tests/create/", TestCreateView.as_view(), name="test_create"),
    path("tests/<int:id>/delete/", TestDeleteView.as_view(), name="test_delete"),
    path("tests/<int:id>/", TestUpdateView.as_view(), name="test_update"),
    path("tests/<int:test_id>/questions/create", CreateTestQuestionsView.as_view(), name="test_questions_create"),
    path("tests/<int:test_id>/", include(question_router.urls)),
    path("tests/<int:test_id>/", include(range_router.urls)),
    path("tests/<int:id>/sessions/", SessionListView.as_view(), name="session_list"),
    path("tests/<int:test_id>/sessions/<int:session_id>/", SessionDetailView.as_view(), name="session_detail"),
    path("tests/import", TestImportJSONView.as_view(), name="import_json"),
    path("tests/<int:id>/export.json", TestExportJSONView.as_view(), name="export_json"),
    path("tests/<int:id>/export.docx", TestExportDocxView.as_view(), name="export_docx"),
    path("run_test/<str:uuid>/", SessionCreateView.as_view(), name="session_create"),
    path("download-answers/<int:test_id>/", download_test_answers, name="download_answers"),
    path("results/", TestResultsView.as_view(), name="tests_results"),
    path("api/radarChart/", ChildSessionsRadarChartView.as_view(), name="child_radar_chart"),
    path("api/diagnostics/", DiagnosticsListAPIView.as_view(), name="diagnostics_list"),
    path("api/", include(test_router.urls)),
    path("external/", external, name="external"),
    path("external_child/", external_child, name="external_child"),
    path("subject_areas/", SubjectAreasView.as_view(), name="subject_areas"),
    path(
        "tests_external/<int:test_id>/sessions/<int:session_id>/", TestExternalListView.as_view(), name="tests_external"
    ),
    path(
        "download_docx_interpretation_text/sessions/<int:session_id>/",
        download_interpretation_docx,
        name="download_interpretation_docx",
    ),
    path(
        "download_ind_edu_program_text_docx/sessions/<int:session_id>/",
        download_ind_edu_program_text_docx,
        name="download_ind_edu_program_text_docx",
    ),
    path("select_group/", SelectGroupView.as_view(), name="select_group"),
    path("select_child/", SelectChildView.as_view(), name="select_child"),
    path("child/<int:id>/conclusions/", ChildConclusionAPIView.as_view(), name="child_conclusion"),
]
