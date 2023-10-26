from django.urls import include, path
from rest_framework.routers import DefaultRouter

from surveys import views

router = DefaultRouter(trailing_slash=True)

urlpatterns = [
    path("", include(router.urls)),
    path("tests/common/", views.CommonSurveysApiView.as_view()),
    path("tests/portrait/", views.PortraitSurveysApiView.as_view()),
    path("children/<int:child_id>/tests/", views.PortraitSurveysByChildIdApiView.as_view()),
    path("children/<int:child_id>/survey_result/<int:survey_id>/", views.SurveyResultAPIView.as_view()),
    path("children/<int:child_id>/surveys/<int:survey_id>/", views.SurveysApiView.as_view()),
    path("surveys/synchronize/", views.SynchronizeSurveysApiView.as_view()),
    path(
        "children/<int:child_id>/tests/<int:survey_result_id>/export_excel/",
        views.SurveyResultExcelView.as_view({"get": "list"}),
    ),
]
