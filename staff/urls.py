from django.urls import include, path
from rest_framework.routers import DefaultRouter

from staff import views
from staff.views import PedagogicalCertificationViewSet, PedagogicalCertificationStatsView

router = DefaultRouter(trailing_slash=True)

router.register("specialists", views.SpecialistViewSet, basename="specialists")
router.register("feedback", views.FeedBackViewSet, basename="feedback")
router.register("event", views.EventViewSet, basename="events")
router.register("pedagogical_certifications", PedagogicalCertificationViewSet, basename="pedagogical_certifications")

urlpatterns = [
    path("", include(router.urls)),
    path(
        "pedagogical_certifications/stats",
        PedagogicalCertificationStatsView.as_view(),
        name="pedagogical_certification_stats",
    ),
]
