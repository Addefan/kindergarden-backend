from django.urls import include, path
from rest_framework.routers import DefaultRouter

from consultations import views

router = DefaultRouter(trailing_slash=True)
router.register("consultations", views.ConsultationViewSet, basename="consultations")
router.register("primaryDiagnostics", views.PrimaryDiagnosticViewSet, basename="primary_diagnostics")

urlpatterns = [
    path("", include(router.urls)),
    path("appointments", views.AppointmentViewSet.as_view({"get": "list"}), name="appointments"),
    path("consultations/availableTimes", views.SpecialistsAvailableTimeView.as_view(), name="available_times"),
]
