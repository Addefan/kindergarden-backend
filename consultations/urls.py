from django.urls import include, path
from rest_framework.routers import DefaultRouter

from consultations import views

router = DefaultRouter(trailing_slash=True)
router.register("consultations", views.ConsultationViewSet, basename="consultations")
router.register("primaryDiagnostics", views.PrimaryDiagnosticViewSet, basename="primary_diagnostics")

urlpatterns = [
    path("", include(router.urls)),
    path("appointments", views.AppointmentsListView.as_view(), name="appointments"),
    path(
        "consultations/availableTimes",
        views.SpecialistsConsultationAvailableTimesView.as_view(),
        name="consultation_available_times",
    ),
    path(
        "primaryDiagnostics/specialistAvailableTimes/<int:pk>",
        views.SpecialistsPrimaryDiagnosticAvailableTimesView.as_view({"get": "retrieve"}),
        name="diagnostic_available_times",
    ),
    path("selectAvailableTime", views.index_view, name="select_available_time"),
    path(
        "consultationsPrimaryDiagnosticAnalytics",
        views.ConsultationsPrimaryDiagnosticAnalyticsView.as_view(),
        name="consultations_primary_diagnostic_analytics",
    ),
]
