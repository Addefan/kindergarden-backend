from django.urls import include, path
from rest_framework.routers import DefaultRouter

from children import views

router = DefaultRouter(trailing_slash=True)

router.register("children/application", views.ApplicationViewSet, basename="application")
router.register("children", views.ChildViewSet, basename="children")
router.register("children_search", views.ChildSearchView, basename="children_search")


urlpatterns = [
    path("", include(router.urls)),
    path("children_count/", views.CountChildView.as_view(), name="count_children"),
]
