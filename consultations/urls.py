from django.urls import include, path
from rest_framework.routers import DefaultRouter

from consultations import views

router = DefaultRouter(trailing_slash=True)
router.register("consultations", views.ConsultationViewSet, basename="consultations")
router.register("primaryDiagnostics", views.PrimaryDiagnosticViewSet, basename="primary_diagnostics")
router.register("appointments", views.AppointmentViewSet, basename="appointments")

urlpatterns = [
    path("", include(router.urls)),
    path("consultations/availableTimes", views.SpecialistsAvailableTimeView.as_view(), name="available_times"),
]
