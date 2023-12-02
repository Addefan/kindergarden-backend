from django.urls import include, path
from rest_framework.routers import DefaultRouter

from parents import views

router = DefaultRouter(trailing_slash=True)

router.register("parents", views.ParentsViewSet, basename="parents")
router.register("passports", views.PassportsViewSet, basename="passports")

urlpatterns = [
    path("", include(router.urls)),
]
